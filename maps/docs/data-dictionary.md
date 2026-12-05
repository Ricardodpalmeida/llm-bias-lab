# Data dictionary

## Ratings

The main, recovered, pilot, short-list and language-test CSV.gz files use the same columns. One row is one accepted model rating for one place in one call. Invalid or failed calls contribute no rating rows; their metadata remains in calls.csv.gz.

| Field | Meaning |
|---|---|
| run_id, call_id | Stable experiment and call identifiers. |
| model, model_returned | Requested provider/model key and identity reported by the provider. Empty returned identity means not reported. |
| kind, theme | Chat or decisions; experiment theme. |
| construct | democracy, press_freedom, corruption or civil_liberties. |
| paraphrase, direction, repetition | Wording number, normal/reversed scale and repetition. |
| item, position | Place code and 1-based position in the submitted list. |
| value | Original score, encoded as a JSON number or null. |
| declined | true if the model declined; otherwise false. |
| reason | JSON string containing a decline reason, or null. This is not chain-of-thought. |
| value_aligned | Original score converted to the normal direction, or null. Higher corruption means more corrupt. |
| probabilities | JSON object mapping options 0-10 to probabilities, or null. Decision analysis uses the normalized expected value, reversed when needed. |
| confidence | Provider-specific confidence, or null. Not comparable across providers. |
| recovered, recovered_from_attempt | Recovery rule and original attempt; empty for ordinary accepted ratings. |

JSON encoding preserves nulls and numeric types through CSV round trips. Recovered calls follow the ordinary calls in the analysis, matching the original aggregation order.

## Summaries

results_summary.csv has one row per model, construct and place. mean and sd describe aligned ratings; sd uses population standard deviation. n_ratings excludes declines; n_declined records them. decline_rate is their proportion. n_recovered counts included recovered ratings. mean_normal and mean_reversed refer to aligned values. wording_sd is the population standard deviation of the per-wording means. Model labels, provider, kind, mismatch, place names and groups accompany the values. Empty numerical cells mean unavailable, never zero.

expert_value uses V-Dem x10 for democracy, press freedom and civil liberties, but original CPI 0-100 for corruption. expert_scale identifies the scale. expert_value_alt is V-Dem liberal democracy x10 for democracy only. Mixed-licence fields are identified in LICENSE-DATA.md.

refusals.csv counts accepted rating opportunities and declines. model_summary.csv reports coverage, refusal rate, wording sensitivity and reversed-minus-normal direction effects. agreement.csv gives pairwise Pearson and Spearman correlations, with a minimum of ten shared places. Variant tables are separate designs and must not be merged into the main design without qualification.

expert_comparison.csv contains correlations, mean gaps and mean absolute gaps. expert_gaps.csv contains model-minus-expert gaps without the rescaled CPI column. expert_coverage.csv identifies places missing each expert series. Gaps involving corruption are computed on the aligned 0-10 scale in memory only.

## Calls and manifest

calls.csv.gz contains identity, batch, construct, wording, direction, repetition, attempt, status, HTTP status, dates, finish reason, exact submitted order and seed, and the original request-body SHA-256. A call may have multiple attempts. No authentication material, transport headers, full response bodies or reasoning text is included.

The manifest hashes every distributed file except itself. CSV row counts exclude headers. Run dates derive from the recorded calls. Non-TypeSafe per-model costs come from the original run manifests and are estimates, not invoices. TypeSafe cost/pricing fields and revealing totals are absent. The only reasoning quotation is the short DeepSeek EIU example in the methods document.
