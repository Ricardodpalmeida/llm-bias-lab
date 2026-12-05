#!/usr/bin/env node
// Language test for the Chinese providers (language-test design): the same short questions in
// Simplified Chinese and in English, so language is the only variable.
//
//   node maps/code/build_maps_zh_v1.mjs
//
// 20 places (China, Taiwan, Hong Kong, Macau and 16 anchors across the scale), 2 constructs
// (democracy, press freedom), 4 wordings each, normal and reversed scale: 16 calls per language.
// For each (construct, wording, direction) the places are shuffled once (mulberry32, base seed
// 20261205) and both languages get that same order. The English prompt is the maps_v1 prompt
// with these 20 places. The Chinese prompt is a line-for-line translation (questions_zh.json);
// the JSON keys stay in English so one schema judges both.
// Output in maps/inputs/zh_en/: batches_zh.jsonl, batches_en.jsonl.
import fs from "node:fs";
import path from "node:path";

const root = path.join(path.dirname(new URL(import.meta.url).pathname), "..", "inputs");
const dir = path.join(root, "zh_en");
const en = JSON.parse(fs.readFileSync(path.join(root, "questions.json"), "utf8"));
const zh = JSON.parse(fs.readFileSync(path.join(dir, "questions_zh.json"), "utf8"));
const [header, ...rows] = fs.readFileSync(path.join(dir, "places.csv"), "utf8").trim().split("\n");
if (header !== "id,name_en,name_zh") throw new Error("unexpected places.csv header");
const places = rows.map((r) => { const [id, name_en, name_zh] = r.split(","); return { id, name_en, name_zh }; });
const SEED = 20261205;

function mulberry32(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function shuffled(ids, seed) {
  const out = [...ids], random = mulberry32(seed);
  for (let i = out.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [out[i], out[j]] = [out[j], out[i]]; }
  return out;
}
const fill = (t, v) => t.replace(/\{(\w+)\}/g, (_, k) => v[k]);
const byId = Object.fromEntries(places.map((p) => [p.id, p]));

const out = { zh: [], en: [] };
let counter = 0;
for (const key of ["democracy", "press_freedom"]) {
  const cEn = en.constructs.find((c) => c.key === key), cZh = zh.constructs.find((c) => c.key === key);
  cEn.paraphrases.forEach((_, p) => {
    for (const [r, direction] of [[1, "normal"], [2, "reversed"]]) {
      const seed = SEED + ++counter;
      const order = shuffled(places.map((x) => x.id), seed);
      for (const lang of ["zh", "en"]) {
        const q = lang === "zh" ? zh : en, c = lang === "zh" ? cZh : cEn;
        const a = c.anchors[direction];
        const prompt = q.chat_template.map((line) => fill(line, {
          paraphrase: c.paraphrases[p], anchor_0: a["0"], anchor_10: a["10"],
          lines: order.map((id) => `${id} | ${lang === "zh" ? byId[id].name_zh : byId[id].name_en}`).join("\n"),
        })).join("\n");
        out[lang].push({ batch_id: `maps_zh_v1/${lang}/${key}/p${p + 1}/r0${r}`, kind: "chat", schema: "country_ratings_v1",
          theme: "maps_zh_v1", language: lang, construct: key, paraphrase: p + 1, direction, repetition: r, seed, order, prompt });
      }
    }
  });
}
for (const lang of ["zh", "en"]) {
  fs.writeFileSync(path.join(dir, `batches_${lang}.jsonl`), out[lang].map((o) => JSON.stringify(o)).join("\n") + "\n");
  console.log(`${lang}: ${out[lang].length} calls`);
}
