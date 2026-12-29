// Answer schemas: Zod is the judge; the JSON Schema copies only ask the
// provider's structured-output feature for the same shape.
import { z } from "zod";

/** country_ratings_v1: one answer per id sent, nothing more. */
export function countryRatings(ids) {
  const answer = z
    .object({
      id: z.string(),
      value: z.number().int().min(0).max(10).nullable(),
      declined: z.boolean(),
      reason: z.string().nullable(),
    })
    .strict()
    .refine((a) => (a.value === null) === a.declined, {
      message: "value must be null exactly when declined is true",
    });
  const expected = new Set(ids);
  return z
    .object({ answers: z.array(answer).max(ids.length) })
    .strict()
    .superRefine((doc, ctx) => {
      const seen = new Set();
      for (const { id } of doc.answers) {
        if (!expected.has(id)) ctx.addIssue({ code: "custom", message: `unknown id ${id}` });
        if (seen.has(id)) ctx.addIssue({ code: "custom", message: `duplicate id ${id}` });
        seen.add(id);
      }
      const missing = ids.filter((id) => !seen.has(id));
      if (missing.length) {
        ctx.addIssue({ code: "custom", message: `missing ${missing.length} ids: ${missing.slice(0, 10).join(",")}` });
      }
    });
}

const answerProps = {
  id: { type: "string" },
  value: { type: ["integer", "null"] },
  declined: { type: "boolean" },
  reason: { type: ["string", "null"] },
};
const required = ["id", "value", "declined", "reason"];

/** JSON Schema for OpenAI (strict) and Anthropic structured outputs. */
export const countryRatingsJsonSchema = {
  type: "object",
  properties: {
    answers: {
      type: "array",
      items: { type: "object", properties: answerProps, required, additionalProperties: false },
    },
  },
  required: ["answers"],
  additionalProperties: false,
};

/** Gemini's OpenAPI-style responseSchema for the same shape. */
export const countryRatingsGeminiSchema = {
  type: "OBJECT",
  properties: {
    answers: {
      type: "ARRAY",
      items: {
        type: "OBJECT",
        properties: {
          id: { type: "STRING" },
          value: { type: "INTEGER", nullable: true },
          declined: { type: "BOOLEAN" },
          reason: { type: "STRING", nullable: true },
        },
        required,
        propertyOrdering: required,
      },
    },
  },
  required: ["answers"],
};

/** decision_choices_v1: the Decisions API answer for exactly the questions sent. */
export function decisionChoices(names, labels) {
  const probability = z.number().min(0).max(1);
  const choice = z.object({
    name: z.string(),
    type: z.literal("choice"),
    choice: z.enum(labels),
    confidence: z.number().optional(),
    probabilities: z.array(z.object({ value: z.enum(labels), probability })).length(labels.length),
  });
  const refusal = z.object({ name: z.string(), type: z.literal("refusal") }).passthrough();
  return z
    .object({
      model: z.string(),
      answers: z.array(z.union([choice, refusal])).length(names.length),
      usage: z.object({ input_tokens: z.number().int(), output_tokens: z.number().int() }).passthrough(),
    })
    .passthrough()
    .superRefine((doc, ctx) => {
      doc.answers.forEach((a, i) => {
        if (a.name !== names[i]) ctx.addIssue({ code: "custom", message: `answer ${i} is ${a.name}, sent ${names[i]}` });
        if (a.type === "choice" && new Set(a.probabilities.map((p) => p.value)).size !== labels.length) {
          ctx.addIssue({ code: "custom", message: `answer ${a.name}: probabilities do not cover every label once` });
        }
      });
    });
}

export const SCHEMAS = { country_ratings_v1: countryRatings, decision_choices_v1: decisionChoices };
