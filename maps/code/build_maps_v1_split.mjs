#!/usr/bin/env node
// Short-list variant of the maps_v1 chat batches (GPT-4o only, decided 2026-12-05).
//
//   node maps/code/build_maps_v1_split.mjs
//
// GPT-4o could not answer a list of 202 places in one call. This splits every chat batch of
// maps/inputs/batches.jsonl into 4 calls of about 50 places (51, 51, 50, 50), keeping
// the batch's own shuffled order: chunk 1 is places 1-51 of that order, and so on. The prompt is
// the batch's prompt with only that chunk's place lines kept; every other line is unchanged.
// Output: maps/inputs/batches_split50.jsonl, one line per call, with "chunk" 1-4 and
// batch ids like maps_v1/democracy/p1/r01/c1.
import fs from "node:fs";

const dir = new URL("../inputs/", import.meta.url);
const batches = fs.readFileSync(new URL("batches.jsonl", dir), "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
const SIZES = [51, 51, 50, 50];
const out = [];
for (const b of batches) {
  if (b.order.length !== 202) throw new Error(`${b.batch_id}: ${b.order.length} places, expected 202`);
  const lines = b.prompt.split("\n");
  const start = lines.indexOf("Places (code | name):") + 1;
  const placeLines = lines.slice(start, start + 202);
  placeLines.forEach((l, i) => { if (!l.startsWith(`${b.order[i]} | `)) throw new Error(`${b.batch_id}: line ${i} is not ${b.order[i]}`); });
  let at = 0;
  SIZES.forEach((n, c) => {
    const order = b.order.slice(at, at + n);
    const prompt = [...lines.slice(0, start), ...placeLines.slice(at, at + n), ...lines.slice(start + 202)].join("\n");
    out.push({ ...b, batch_id: `${b.batch_id}/c${c + 1}`, chunk: c + 1, chunks: SIZES.length, design: "split50", order, prompt });
    at += n;
  });
}
fs.writeFileSync(new URL("batches_split50.jsonl", dir), out.map((o) => JSON.stringify(o)).join("\n") + "\n");
console.log(`${out.length} calls from ${batches.length} batches`);
