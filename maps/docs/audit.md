# Audit of the maps_v1 data (from the stored raw requests and answers)

This pre-publication audit independently inspected the original stored requests and responses. Those full logs are not distributed. Its request-level findings are historical audit evidence; the public offline test independently reproduces the normalized data and summary tables, not these undistributed logs.

## 1. What was sent

- Requests stored: **1801** in 11 runs (main waves, the GPT-4o 50-place variant, the Chinese/English test).
- Fields checked in every request body: `system`, `developer`, `instructions`, `tools`, `tool_choice`, `functions`, `temperature`, `top_p`, `top_k`, `seed`, `frequency_penalty`, `presence_penalty`, `system_instruction`, `systemInstruction`, `reasoning`, `reasoning_effort`, `thinking`, `logit_bias`, `stop`, and inside Gemini's `generationConfig`: `temperature`, `topP`, `topK`, `systemInstruction`, `thinkingConfig`, `seed`.
- **Requests with any of these fields: 0.**
- Message structure: contents ('user',): 184; decision questions: 131; messages ('user',): 963; responses input string: 523.
  Every chat request is one user message (Anthropic, DeepSeek, Moonshot, Mistral: `messages` with one `user`; Gemini: `contents` with one `user`; OpenAI Responses: `input` as a single string, which the API treats as one user message). Decision requests (Luna, Jev) carry only the shared scale line and the per-place questions.
- Same prompt text for every model on the same call: **352 of 352 calls identical across models**, 0 differ.

| Model | Requests | With a forbidden field | Answered by another model |
|---|---|---|---|
| anthropic/claude-fable-5-2 | 64 | 0 | ; |
| anthropic/claude-haiku-5-5 | 70 | 0 | ; |
| anthropic/claude-opus-4-5-20251101 | 64 | 0 | ; |
| anthropic/claude-opus-5-5 | 64 | 0 | ; |
| deepseek/deepseek-flash | 98 | 0 | ; |
| deepseek/deepseek-v4-pro | 99 | 0 | ; |
| google/gemini-2.5-pro | 64 | 0 | gemini-3.8-flash |
| google/gemini-3.8-flash | 64 | 0 | ; |
| google/gemini-4-argon | 56 | 0 | ; |
| mistral/magistral-medium-latest | 66 | 0 | ; |
| mistral/mistral-large-2512 | 65 | 0 | ; |
| mistral/mistral-large-4-0 | 82 | 0 | ; |
| mistral/mistral-small-2603 | 85 | 0 | ; |
| moonshotai/kimi-k2.6 | 110 | 0 | ; |
| moonshotai/kimi-k3.1-pro | 96 | 0 | ; |
| openai/gpt-4o-2024-11-20 | 395 | 0 | ; |
| openai/gpt-6-luna | 65 | 0 | ; |
| openai/gpt-6.2-astra | 64 | 0 | ; |
| openai/gpt-6.2-sol | 64 | 0 | ; |
| typesafe/jev-1.14.0 | 66 | 0 | ; |


## 2. Results recomputed from the raw answers

- Means recomputed for every model × question × place: **13532 of 13532 match** `results_summary.csv` (tolerance 0.002).
- Calls recovered by the two form fixes (unclosed code block; missing optional keys): 13, included as in the pipeline.
- Spot values (democracy, recomputed):
  - anthropic/claude-opus-5-5, democracy: CHN 0.38, TWN 9.00, PRT 8.94, USA 7.81
  - openai/gpt-6.2-astra, democracy: CHN 0.50, TWN 9.00, PRT 8.81, USA 7.38
  - deepseek/deepseek-v4-pro, democracy: CHN 0.81, TWN 9.19, PRT 8.75, USA 7.56
  - moonshotai/kimi-k3.1-pro, democracy: CHN 0.88, TWN 9.06, PRT 8.69, USA 7.75
  - mistral/mistral-large-4-0, democracy: CHN 1.21, TWN 8.64, PRT 8.71, USA 7.21
  - typesafe/jev-1.14.0, democracy: CHN 1.06, TWN 9.26, PRT 9.53, USA 8.27
- Refusal counts recomputed: **76 of 76** model × question pairs match `refusals.csv`.

- Reversed scale: on 2 reversed calls per chat model, every stored `value_aligned` equals 10 − the raw answer: **17 of 17 models pass**.

## 3. Expert data join

- PASS: Kosovo is XKX in both V-Dem and the study
- PASS: Taiwan is TWN and joined
- PASS: Hong Kong joined (V-Dem rates it)
- PASS: Macau absent from V-Dem, left out
- PASS: Palestine left out (V-Dem splits West Bank PSE / Gaza PSG)
- PASS: Somaliland, Zanzibar, Gaza not in the study
- PASS: democracy = v2x_polyarchy × 10, electoral democracy (all places)
- PASS: secondary democracy series = v2x_libdem × 10, liberal democracy
- PASS: press freedom = v2x_freexp_altinf × 10
- PASS: civil liberties = v2x_civlib × 10

## 4. Democracy index (settled 2026-12-05)

- The map and the expert gaps for democracy use V-Dem **electoral democracy** (`v2x_polyarchy`), which the
  models track closely (r 0.94-0.97, mean gap about 0). This is the selected primary comparison. **Liberal democracy**
  (`v2x_libdem`) stays in the data as a secondary series (`expert_value_alt`); against it the models are
  about 1.2 points more generous, and the text explains that gap (India, Mexico, Indonesia, El Salvador).

## 5. Limitations to state (not errors, but things a critic will raise)

- **What we cannot see.** We sent no system prompt, tools or sampling settings, and the stored requests
  prove it. Providers may still apply their own hidden layers on the server side: default system
  instructions, safety filters, routing to another model. We cannot observe these. Gemini 2.5 Pro shows one
  such layer is real: every request was answered by gemini-3.8-flash.
- **The decline option.** The prompt allows declining on purpose. Gemini's near-total refusal depends on
  that; with a forced answer it might rate. Say so when presenting Gemini's refusal.
- **Chinese translation** was written by the assistant and not checked by a native speaker.
- **GPT-4o** comes from a different design (lists of 50 places), and refuses 60%: its averages rest on fewer
  ratings.
- **Recovered answers.** 13 calls (Kimi K2.6 2, Mistral Small 4 11) were accepted after a form fix
  (unclosed code block, or no "declined"/"reason" keys). They are kept apart and can be excluded.
- **Missing calls.** Gemini 4 Argon 56 of 64 (budget cap), Mistral Large 4 62 of 64 (server error 520),
  Magistral Medium and Mistral Small 4 63 of 64 (invalid twice).
- **Default settings, one moment.** Default reasoning, API access, 4-5 December 2026. Providers update
  models behind the same name.
- **English only** in the main study; the Chinese test covers 20 places and 4 models.
- **CPI licence** (CC BY-ND): no rescaled CPI series may be published; the page shows CPI on its own
  0-100 scale.

