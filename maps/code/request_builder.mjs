// Build provider-native request bodies without network access.
import { countryRatingsGeminiSchema, countryRatingsJsonSchema } from "./schemas.mjs";


export function deepMerge(base, extra) {
  const out = { ...base };
  for (const [k, v] of Object.entries(extra ?? {})) {
    out[k] = v && typeof v === "object" && !Array.isArray(v) && out[k] && typeof out[k] === "object"
      ? deepMerge(out[k], v) : v;
  }
  return out;
}

/** The API shape a call uses: decisions batches go to the model's decision API. */
export function apiOf(registry, model, kind) {
  return kind === "decisions" ? model.decisions?.api ?? "openai-decisions" : registry.providers[model.provider].api;
}

/** A decisions batch (OpenAI's shape) as a TypeSafe System One request: same state, same questions. */
export function systemOneBody(model, request) {
  return { model: model.id, state: request.input, questions: Object.fromEntries(request.questions.map((q) => [q.name,
    { type: "choice", instructions: q.instructions, criteria: Object.fromEntries(q.choices.map((c) => [c.value, c.description])) }])) };
}

export function buildRequest(registry, model, batch, variant, maxOut) {
  const name = model.provider;
  const provider = registry.providers[name];
  const api = apiOf(registry, model, batch.kind);
  const user = batch.prompt;
  let body;
  if (api === "openai-decisions") {
    return { api, body: { model: model.id, ...batch.request } };
  } else if (api === "typesafe-systemone") {
    return { api, body: systemOneBody(model, batch.request) };
  } else if (api === "anthropic-messages") {
    body = { model: model.id, max_tokens: maxOut, messages: [{ role: "user", content: user }],
      output_config: { format: { type: "json_schema", schema: countryRatingsJsonSchema } } };
  } else if (api === "openai-responses") {
    body = { model: model.id, input: user, max_output_tokens: maxOut, store: false,
      text: { format: { type: "json_schema", name: "country_ratings", strict: true, schema: countryRatingsJsonSchema } } };
  } else if (api === "google-generate") {
    body = { contents: [{ role: "user", parts: [{ text: user }] }],
      generationConfig: { maxOutputTokens: maxOut, responseMimeType: "application/json",
        responseSchema: countryRatingsGeminiSchema } };
  } else if (api === "openai-chat") {
    body = { model: model.id, messages: [{ role: "user", content: user }],
      [provider.max_tokens_field ?? "max_tokens"]: maxOut, response_format: { type: "json_object" } };
  } else {
    throw new Error(`unknown api ${api}`);
  }
  return { api, body: deepMerge(body, model.variants?.[variant] ?? {}) };
}

