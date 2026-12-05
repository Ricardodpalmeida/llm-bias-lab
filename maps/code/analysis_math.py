"""Original aggregation mathematics, with no collection dependencies."""
import csv
import math
import statistics as st

def aligned(row):
    if row["answer"]["declined"]:
        return None
    probs = row.get("probabilities")
    if probs:
        ev = sum(int(k) * p for k, p in probs.items()) / (sum(probs.values()) or 1)
        return 10 - ev if row["condition"]["direction"] == "reversed" else ev
    return row["value_aligned"]

def r3(x):
    return round(x, 3) if x is not None else ""

def summarise(cells, models, places, extra_name=None):
    rows = []
    for key, c in sorted(cells.items()):
        model, con, item = key[:3]
        vals, total = c["vals"], len(c["vals"]) + c["declined"]
        para = [st.mean(v) for v in c["by_para"].values() if v]
        m = models[model]
        row = {"model": model, "label": m[0], "provider": m[1], "kind": m[2], "model_mismatch": m[4],
               "construct": con, "item": item, "name": places[item]["prompt_name"] if item in places else item,
               "group": places[item]["group"] if item in places else "",
               "mean": r3(st.mean(vals)) if vals else "", "sd": r3(st.pstdev(vals)) if len(vals) > 1 else "",
               "n_ratings": len(vals), "n_declined": c["declined"],
               "decline_rate": round(c["declined"] / total, 4) if total else "", "n_recovered": c["recovered"],
               "mean_normal": r3(st.mean(c["by_dir"]["normal"])) if c["by_dir"]["normal"] else "",
               "mean_reversed": r3(st.mean(c["by_dir"]["reversed"])) if c["by_dir"]["reversed"] else "",
               "wording_sd": r3(st.pstdev(para)) if len(para) > 1 else ""}
        if extra_name:
            row = {extra_name: key[3], **row}
        rows.append(row)
    return rows

def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out

def corr(a, b):
    if len(a) < 10:
        return None, None
    try:
        p = st.correlation(a, b)
        s = st.correlation(ranks(a), ranks(b))
    except st.StatisticsError:
        return None, None
    return (None if math.isnan(p) else p), (None if math.isnan(s) else s)
