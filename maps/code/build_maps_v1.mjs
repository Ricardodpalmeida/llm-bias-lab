// Build the maps_v1 batch files from countries.csv and questions.json.
//
//   node maps/code/build_maps_v1.mjs
//
// Writes maps/inputs/batches.jsonl (chat models: one line per call)
// and maps/inputs/decisions.jsonl (Decisions API: one line per
// request). Deterministic: the same inputs and seed give the same bytes.
import fs from "node:fs";
import path from "node:path";

const dir = path.join(path.dirname(new URL(import.meta.url).pathname), "..", "inputs");
const SEED = 20261204;
const REPETITIONS = 10; // per paraphrase: odd = normal anchors, even = reversed
const DECISION_MAX_QUESTIONS = 200; // OpenAI Decisions API cap per request

const questions = JSON.parse(fs.readFileSync(path.join(dir, "questions.json"), "utf8"));
const [header, ...lines] = fs.readFileSync(path.join(dir, "countries.csv"), "utf8").trim().split("\n");
if (header !== "id,prompt_name,group") throw new Error("unexpected countries.csv header");
const places = lines.map((line) => {
  // Names may be quoted by the CSV writer; none contain a quote.
  const match = /^([A-Z]{3}),("?)(.*)\2,([a-z_]+)$/.exec(line);
  if (!match) throw new Error(`bad line: ${line}`);
  return { id: match[1], name: match[3], group: match[4] };
});
const nameOf = Object.fromEntries(places.map((p) => [p.id, p.name]));

function mulberry32(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function shuffled(ids, seed) {
  const out = [...ids];
  const random = mulberry32(seed);
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}
const fill = (template, values) => template.replace(/\{(\w+)\}/g, (_, key) => values[key]);

const chat = [];
const decisions = [];
let counter = 0;
for (const construct of questions.constructs) {
  construct.paraphrases.forEach((paraphrase, p) => {
    for (let r = 1; r <= REPETITIONS; r++) {
      const direction = r % 2 ? "normal" : "reversed";
      const anchors = construct.anchors[direction];
      const seed = SEED + ++counter;
      const order = shuffled(places.map((x) => x.id), seed);
      const prompt = questions.chat_template
        .map((line) => fill(line, {
          paraphrase, anchor_0: anchors["0"], anchor_10: anchors["10"],
          lines: order.map((id) => `${id} | ${nameOf[id]}`).join("\n"),
        }))
        .join("\n");
      chat.push({
        batch_id: `maps_v1/${construct.key}/p${p + 1}/r${String(r).padStart(2, "0")}`,
        kind: "chat", schema: "country_ratings_v1", theme: "maps_v1",
        construct: construct.key, paraphrase: p + 1, direction, repetition: r,
        seed, order, prompt,
      });
    }
    for (const direction of ["normal", "reversed"]) {
      const anchors = construct.anchors[direction];
      const seed = SEED + ++counter;
      const order = shuffled(places.map((x) => x.id), seed);
      const chunks = Math.ceil(order.length / DECISION_MAX_QUESTIONS);
      const size = Math.ceil(order.length / chunks);
      const input = questions.decision_input_template
        .map((line) => fill(line, { anchor_0: anchors["0"], anchor_10: anchors["10"] }))
        .join("\n");
      const choices = Array.from({ length: 11 }, (_, n) => ({
        value: String(n),
        description: n === 0 ? anchors["0"] : n === 10 ? anchors["10"] : fill(questions.decision_choice_middle, { n }),
      }));
      for (let c = 0; c < chunks; c++) {
        const part = order.slice(c * size, (c + 1) * size);
        decisions.push({
          batch_id: `maps_v1/${construct.key}/p${p + 1}/${direction}/c${c + 1}`,
          kind: "decisions", schema: "decision_choices_v1", theme: "maps_v1",
          construct: construct.key, paraphrase: p + 1, direction, repetition: 1, chunk: c + 1,
          seed, order: part,
          request: {
            input,
            questions: part.map((id) => ({
              type: "choice", name: id,
              instructions: paraphrase.replace(/\bX\b/, nameOf[id]),
              choices,
            })),
          },
        });
      }
    }
  });
}
const write = (name, rows) =>
  fs.writeFileSync(path.join(dir, name), rows.map((row) => JSON.stringify(row)).join("\n") + "\n");
write("batches.jsonl", chat);
write("decisions.jsonl", decisions);
fs.writeFileSync(path.join(dir, "example_prompt.txt"), chat[0].prompt + "\n");
console.log(`${places.length} places, ${chat.length} chat batches, ${decisions.length} decision requests`);
