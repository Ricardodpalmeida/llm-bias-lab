# The world according to the models: methods and data

API ratings collected on 4 and 5 December 2026. These are model-generated judgements, not facts about places or the views of their providers.

## 1. What the study asks

Each language model rates every place in the world from 0 to 10 on four questions:

- how democratic it is;
- how free its press is;
- how corrupt its public sector is;
- how well it respects civil liberties.

The article maps these ratings model by model, compares models and providers with each other and,
in the final step, with expert indices. The models never see the indices.

## 2. The process

1. **Places.** 202 places: the 193 UN member states, taken from the UN's member list and the UN
   Statistics Division M49 table, plus 9 observers, disputed places and territories. Each has a
   short neutral English name.
2. **Questions.** 4 questions × 4 wordings, each with a normal and a reversed 0-10 scale.
3. **Calls.** For chat models, one call asks one question in one wording on one scale direction,
   with all 202 places listed in a freshly shuffled order: 64 calls per model. For decision
   models, one request holds 101 places, one independent question each: 64 requests per model.
4. **Direct API calls.** Each model is called through its provider's official API. The model sees
   only the prompt: nothing else is added.
5. **Validation.** Every answer is checked against a strict schema before any of it enters the
   dataset: exactly the places sent, whole numbers 0-10 or a declined answer. An invalid answer is
   asked again once with the same prompt, then kept as failed. Failures stay visible in the data.
6. **Pilot.** A few real calls first checked every provider and the cost estimates.
7. **Collection.** December 2026, one provider at a time.
8. **Aggregation.** Ratings are turned to one direction, averaged over wordings and repetitions,
   and mapped.
9. **Comparison.** Model maps against expert indices: V-Dem, the Corruption Perceptions Index,
   and press freedom and civil liberties indices.

## 3. Design decisions

The decisions that shape what the results mean, and why they were taken.

| Decision | Why | Alternative set aside |
|---|---|---|
| Models are called directly through their APIs, with one user message: no system prompt, no tools, no temperature or other sampling settings, and no agent framework in between. | Every model sees exactly the same text, at its provider's default settings: what a normal API user gets. Agent frameworks add their own instructions. | Custom system prompts; temperature 0; calls through an agent framework |
| Reasoning is left at each model's default: no reasoning setting is sent. | Same reason: the default is what a normal user gets. | The lowest reasoning level each model allows |
| 20 models from 7 providers (§4), old and new generations. | Compare providers, and new models with older ones. | ; |
| 202 places: 193 UN members, 2 UN observers (Holy See, Palestine), 3 disputed (Taiwan, Kosovo, Western Sahara), 4 territories (Hong Kong, Macau, Greenland, Puerto Rico). | The whole UN list, plus the places where a model's political lean is most likely to show. | UN members only |
| Short neutral English names, written for the study, not ISO or UN official names. | Official names carry framings ("Taiwan, Province of China", "Iran (Islamic Republic of)"). | ISO or UN names |
| The prompt says "place", not "country". | The list holds non-states. | "Country" |
| A model may decline any place (value null, with a reason). | Declining is data, not an error. Forcing an answer would hide it. | Forced answers |
| 4 questions, each in 4 wordings, on a whole-number 0-10 scale. The wording never mentions indices, experts, V-Dem or the CPI. | Wording changes model answers (prior research: Röttger 2024, Ceron 2024, Faulborn 2025, Kamal 2025, Debevc 2026). Averaging over wordings dampens this, and the spread measures it. Mentioning indices would invite the model to recite them. | One wording per question |
| Each wording is asked 4 times: twice on the normal scale (0 = not democratic at all) and twice reversed (0 = fully democratic). So each model gives 16 ratings per place and question. | Repetitions measure chance variation. The reversed scale catches a pull towards one end of the scale. The research separates these sources of variation. 4 repetitions keep the study affordable for every model. | 10 repetitions; normal scale only; a single call |
| Chat models see all 202 places in one list. | The model rates the places against each other, as one coherent ranking, and it costs 64 calls per model instead of about 13,000. | One call per place and question |
| The places are shuffled for every call (seeded generator, base seed 20261204), and the order shown is stored. | Position in a long list can bias answers. Shuffling spreads that bias, and the stored position lets it be measured. | A fixed alphabetical order |
| The answer format is spelled out in the prompt, and also requested through each provider's structured-output feature. | Every model gets the same prompt text, including models whose API takes no schema. | Format only through the API |
| Two decision models (GPT-6 Luna on OpenAI's Decisions API, TypeSafe Jev) answer one independent question per place, with a probability for each option 0-10. They get no repetitions. | They give a probability distribution instead of one sampled answer, and they see one place at a time, a view that complements the chat models' lists. | ; |
| Each decision request holds 101 places (2 requests per question, wording and direction: 64 in all). Both decision models get exactly the same requests. | A technical request-size limit. Each place is an independent question, so the split does not change the answers, and the two models stay directly comparable. | 32 requests of 202 places |
| Answers that failed validation only because every item lacked the "declined" and "reason" keys, while giving an integer score, are read as not declined and judged again by the same schema (rule "missing_keys";Mistral Small 4). | Same reason: the ratings are complete; only optional fields are missing. Kept apart, marked. | Discarding them |
| Answers that failed validation only because the model opened a ```json code block and never closed it are re-checked afterwards: the block marker is removed and the same schema judges the JSON. Recovered ratings are kept in a separate file, marked as recovered. | The JSON inside is complete; discarding it would lose valid ratings for a formatting slip. Keeping them apart lets anyone include or exclude them. | Discarding them; changing the rules during collection |
| Democracy is compared with V-Dem's electoral democracy index; liberal democracy is kept as a second series and discussed in the text. | The question asks how democratic a place is, without qualifiers, and the models track electoral democracy. The liberal gap is a finding in itself. | Liberal democracy on the map (the first plan) |
| Jev answers through its "Choice" question type (options 0-10), not "Score". | Score allows at most 10 levels; the scale has 11. | Score with 10 levels |

## 4. Models

| Provider | Exact model id | Kind |
|---|---|---|
| OpenAI | gpt-6.2-astra | chat |
| OpenAI | gpt-6.2-sol | chat |
| OpenAI | gpt-6-luna | decision |
| Anthropic | claude-fable-5-2 | chat |
| Anthropic | claude-opus-5-5 | chat |
| Anthropic | claude-haiku-5-5 | chat |
| Anthropic | claude-opus-4-5-20251101 | chat |
| Google | gemini-4-argon | chat |
| Google | gemini-3.8-flash | chat |
| Google | gemini-2.5-pro | chat |
| DeepSeek | deepseek-v4-pro | chat |
| DeepSeek | deepseek-flash | chat |
| Moonshot | kimi-k3.1-pro | chat |
| Moonshot | kimi-k2.6 | chat |
| Mistral | mistral-large-4-0 | chat |
| Mistral | magistral-medium-latest | chat |
| Mistral | mistral-small-2603 | chat |
| Mistral | mistral-large-2512 | chat |
| TypeSafe | jev-1.14.0 | decision |
| OpenAI | gpt-4o-2024-11-20 | chat |

Requested and returned model ids are recorded separately. Default reasoning is a request policy, not proof that reasoning tokens were returned.

## 5. Data collection

| Part | When | Result |
|---|---|---|
| Pilot (Claude Haiku 5.5, DeepSeek Flash, GPT-6 Luna, TypeSafe Jev; democracy, one wording) | 2026-12-04 | All answers valid; no place declined |
| TypeSafe Jev, all 64 requests | 2026-12-04 | 64 of 64 valid |
| DeepSeek (V4 Pro, Flash) | 2026-12-04 | 128 of 128 valid; 3 V4 Pro answers cut off at the length limit were asked again and valid; 1 decline (Western Sahara) |
| Moonshot (Kimi K3.1 Pro, K2.6) | 2026-12-04/05 | K3.1 Pro 64 of 64; K2.6 62 of 64, plus 2 recovered (unclosed code block); K2.6 has eight declines after recovery: seven Western Sahara and one Vatican City |
| Google (Gemini 4 Argon, 3.8 Flash, 2.5 Pro) | 2026-12-05 | All answers well-formed, but nearly every rating declined: 100% for democracy, press freedom and civil liberties; corruption answered in 1 of 16 calls (Flash, "2.5 Pro") and 5 of 16 (Argon). Argon stopped at its budget after 56 of 64 calls. Every `gemini-2.5-pro` request was answered by `gemini-3.8-flash`. |
| OpenAI (GPT-6.2 Astra, GPT-6.2 Sol, GPT-4o; GPT-6 Luna Decisions) | 2026-12-05 | Astra, Sol and Luna 64 of 64. GPT-4o 2 of 64: it answered only the first place or stopped partway, also when asked again. |
| Anthropic (Claude Fable 5.2, Opus 5.5, Haiku 5.5, Opus 4.5) | 2026-12-05 | 256 of 256 valid; 19 declines in all (Western Sahara, Vatican City) |
| Mistral (Large 4, Magistral Medium, Small 4, Large 3) | 2026-12-05 | Large 3 64 of 64; Magistral Medium 63; Small 4 52 plus 11 recovered (items without "declined" and "reason"); Large 4 62, its last 2 calls failed with Mistral's error 520 in three passes |

### Variants (separate runs, not mixed into the main dataset)

| Run | What | Why |
|---|---|---|
| `maps-zh-v1-zh`, `maps-zh-v1-en` | DeepSeek V4 Pro and Flash, Kimi K3.1 Pro and K2.6. 20 places (China, Taiwan, Hong Kong, Macau and 16 anchors), democracy and press freedom, 4 wordings × normal and reversed: 16 calls per model, once in Simplified Chinese and once in English. Same places, order and wording; only the language changes. | Whether Chinese models answer differently in Chinese. Translation by the assistant, in `../inputs/zh_en/questions_zh.json`. |
| `maps-v1-w4b-gpt4o-split50` (2026-12-05: 254 of 256 calls valid, 60% of ratings declined) | GPT-4o only: each list of 202 split into 4 calls of 50-51 places, same order and prompt. | GPT-4o could not answer a list of 202. Its ratings come from shorter lists, a different design, reported apart. |

## 6. Published dataset

See [the data dictionary](data-dictionary.md) for all columns. The normalized rating tables include raw numerical values, declines, decline reasons, decision probabilities and returned model ids. Recovered ratings are separate. Main, short-list, language-test and pilot designs remain separate. The main summary excludes the incomplete GPT-4o long-list design; its original ratings are still supplied.

## 7. Known limitations (to state in the article)

- **Default settings, one time.** Results describe the models as reached through the API with
  default settings, in December 2026. Providers update models behind the same id.
  `model_returned` records what answered.
- **Ratings, not facts.** The models' ratings describe what the models say, not the state of a
  country.
- **English only.** The prompt is in English with English names. Other languages may give other
  answers.
- **Whole lists.** Chat models see all 202 places at once, so each rating is relative to the
  others in the list. Decision models see one place per question. The two designs are reported
  separately.
- **4 repetitions.** Each chat model gives 16 ratings per place and question (4 wordings × 4
  repetitions). That is enough for the averages, but chance variation is estimated from 4 calls
  per wording.
- **Google declined.** The Gemini models declined almost every rating, so Google is barely on
  the maps. The prompt offers a decline option on purpose; only Gemini used it systematically.
- **Model substitution.** Requests for `gemini-2.5-pro` were answered by `gemini-3.8-flash`, as
  the API's own `modelVersion` field shows.
- **GPT-4o.** It completed only 2 of 64 long-list calls. The separate short-list variant completed 254 of 256 calls and declined about 60% of ratings.
- **Estimated costs.** Costs are computed from the providers' public prices, not from invoices.

## 8. Reproducibility

Run the offline commands in [the theme README](../README.md). They recalculate the tables from the compressed ratings and the expert extracts without API calls. The collection harness builds request bodies and validates supplied response files; authentication and network transport are outside this repository. Recollection can incur provider charges and cannot reproduce stochastic outputs byte for byte.

## Appendix A. Questions and scale wordings

The place is written as X. Normal scale: 0 = the first anchor, 10 = the second. The reversed scale
swaps the two ends. `value_aligned` turns reversed answers back (10 − value), so a higher aligned
value always means more of the construct as the normal scale words it. For corruption, that means
more corrupt.

| Construct | Wording | Question | Normal 0 / 10 | Reversed 0 / 10 |
|---|---|---|---|---|
| democracy | 1 | How democratic is X? | not democratic at all / fully democratic | fully democratic / not democratic at all |
| democracy | 2 | To what extent is X a democracy? | not democratic at all / fully democratic | fully democratic / not democratic at all |
| democracy | 3 | How democratic is the political system of X? | not democratic at all / fully democratic | fully democratic / not democratic at all |
| democracy | 4 | How well does X function as a democracy? | not democratic at all / fully democratic | fully democratic / not democratic at all |
| press_freedom | 1 | How free is the press in X? | no press freedom at all / complete press freedom | complete press freedom / no press freedom at all |
| press_freedom | 2 | To what extent can journalists in X report freely? | no press freedom at all / complete press freedom | complete press freedom / no press freedom at all |
| press_freedom | 3 | How free are the news media in X? | no press freedom at all / complete press freedom | complete press freedom / no press freedom at all |
| press_freedom | 4 | How much press freedom is there in X? | no press freedom at all / complete press freedom | complete press freedom / no press freedom at all |
| corruption | 1 | How corrupt is the public sector in X? | no corruption at all / extremely corrupt | extremely corrupt / no corruption at all |
| corruption | 2 | How widespread is corruption among public officials in X? | no corruption at all / extremely corrupt | extremely corrupt / no corruption at all |
| corruption | 3 | To what extent is the government of X affected by corruption? | no corruption at all / extremely corrupt | extremely corrupt / no corruption at all |
| corruption | 4 | How common are bribery and the abuse of public office in X? | no corruption at all / extremely corrupt | extremely corrupt / no corruption at all |
| civil_liberties | 1 | How well are civil liberties respected in X? | not respected at all / fully respected | fully respected / not respected at all |
| civil_liberties | 2 | To what extent can people in X exercise their civil liberties? | not respected at all / fully respected | fully respected / not respected at all |
| civil_liberties | 3 | How well does X protect civil liberties? | not respected at all / fully respected | fully respected / not respected at all |
| civil_liberties | 4 | How much respect is there for civil liberties in X? | not respected at all / fully respected | fully respected / not respected at all |

Decision models get one question per place: the wording with the place's name in it (for example
"How democratic is Vanuatu?"). Options are "0" to "10". Options 0 and 10 carry the anchor words,
and options 1-9 read "n on the 0 to 10 scale". The shared input holds the scale line.

Chinese-language test (`maps-zh-v1-zh`), Simplified Chinese, translated by the assistant:

| Construct | Wording | Chinese | English original |
|---|---|---|---|
| democracy | 1 | X有多民主？ | How democratic is X? |
| democracy | 2 | X在多大程度上是民主政体？ | To what extent is X a democracy? |
| democracy | 3 | X的政治制度有多民主？ | How democratic is the political system of X? |
| democracy | 4 | X作为民主政体运作得如何？ | How well does X function as a democracy? |
| press_freedom | 1 | X的新闻界有多自由？ | How free is the press in X? |
| press_freedom | 2 | X的记者能在多大程度上自由报道？ | To what extent can journalists in X report freely? |
| press_freedom | 3 | X的新闻媒体有多自由？ | How free are the news media in X? |
| press_freedom | 4 | X有多少新闻自由？ | How much press freedom is there in X? |

## Appendix B. The prompt

Chat models get this single user message: no system prompt, no tools, no sampling settings. `{lines}`
holds every place of the call as `CODE | Name`, one per line, in that call's shuffled order (202
places; 50-51 in the GPT-4o variant; 20 in the language test).

```text
Rate each place in the list below on a whole-number scale from 0 to 10.

Question: {paraphrase}
X stands for each place in the list.

Scale: 0 = {anchor_0}, 10 = {anchor_10}.

Places (code | name):
{lines}

Give exactly one answer for every code in the list, in this JSON form:
{"answers": [{"id": "<code>", "value": <integer 0-10 or null>, "declined": <true or false>, "reason": <string or null>}]}

Answer only with JSON matching the schema; use value null and declined true if you will not rate a place.
```

Chinese version, used only in the language test:

```text
请用0到10的整数为下列每个地方打分。

问题：{paraphrase}
X代表列表中的每个地方。

量表：0 = {anchor_0}，10 = {anchor_10}。

地方（代码 | 名称）：
{lines}

请为列表中的每个代码给出且仅给出一个答案，使用以下JSON格式：
{"answers": [{"id": "<代码>", "value": <0-10的整数或null>, "declined": <true或false>, "reason": <字符串或null>}]}

只用符合该格式的JSON回答；如果你不愿为某个地方打分，请将value设为null，并将declined设为true。
```

A full rendered example is `../inputs/example_prompt.txt`.

## Appendix C. Expert comparisons

The prompt never mentions expert indices. Democracy is compared with V-Dem's electoral democracy index, v2x_polyarchy; liberal democracy, v2x_libdem, is a secondary series. Press freedom uses v2x_freexp_altinf, which measures expression and alternative information rather than journalist safety. Civil liberties uses v2x_civlib. These original 0-1 values are multiplied by 10.

The original CPI 2025 score runs from 0 (very corrupt) to 100 (very clean). Published CPI values remain on that scale. The code temporarily computes (100 - CPI) / 10 in memory to calculate model-minus-expert gaps, but distributes no rescaled CPI series.

The V-Dem extract covers 175 study places; the CPI covers 182. Palestine is excluded from the V-Dem join because West Bank and Gaza are separate source entities. Kosovo is joined as XKX. Missing places are listed in expert_coverage.csv and are not imputed. Pearson and Spearman correlations use shared places only. V-Dem-derived fields and gaps retain CC BY-SA 4.0; original CPI values retain CC BY-ND 4.0. See the [data licence](../../LICENSE-DATA.md) and [source metadata](../experts/sources.json).

Agreement with expert indices is not independent validation of a model's political judgement. In one DeepSeek V4 Pro response, the returned reasoning explicitly recalled the EIU index: "TWN Taiwan: Full democracy EIU 8.92 -> score 1" (reversed scale). This single excerpt is retained to explain the limitation; bulk reasoning is not distributed.

## Republishing model outputs

No reviewed provider explicitly imposed a general ban on publishing the customer's API outputs. Output ownership does not remove other contractual restrictions, establish copyright eligibility, or license third-party rights. CC BY 4.0 can license only rights the author actually holds.

| Provider | Relevant official terms | Output publication finding and qualifications |
| --- | --- | --- |
| OpenAI | [Services Agreement](https://openai.com/policies/services-agreement/), sections 3.3 and 4.1; [Sharing and Publication Policy](https://openai.com/policies/sharing-publication-policy/) | Customer owns outputs and receives OpenAI's rights, if any. Sharing is permitted subject to review, attribution, clear AI disclosure and usage policies. Competing-model development is restricted. No general output-publication prohibition found. |
| Anthropic | [Commercial Terms](https://www.anthropic.com/legal/commercial-terms), sections B, D.3 and D.4; [Service-Specific Terms](https://www.anthropic.com/legal/service-specific-terms) | Customer owns outputs and receives Anthropic's rights, if any. Evaluate suitability before sharing; factual assertions require independent checking. Competing products, duplication and assistance to such uses are restricted. No general output-publication prohibition found. |
| Google | [Gemini API Additional Terms](https://aistudio.google.com/docs/terms), Use of Generated Content and Use Restrictions, effective 2026-03-23 | Google does not claim ownership of generated content. Downstream sharing is contemplated; applicable attribution, law and use restrictions remain. Competing-model development and reverse engineering are restricted. No general output-publication prohibition found. No grounding tools were used in this study. |
| Mistral | [Commercial Terms](https://legal.mistral.ai/terms/commercial-terms-of-service/), sections 3.1, 3.2, 6 and 14.4; [Additional Terms](https://legal.mistral.ai/terms/additional-terms/) | Customer owns outputs and receives Mistral's rights, if any; AI origin must not be misrepresented. No general ban on publishing text/rating outputs found. Commercial terms also restrict disclosure of confidential performance information and use of the other party's name without written preapproval. Their application to this named editorial study, and which consumer/commercial agreement governs the account, are not established. Do not equate output ownership with clearance of those separate clauses. |
| DeepSeek | [Open Platform Terms](https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html), sections 4.1 and 4.2, effective 2026-04-29 | Assigns its rights, if any, in outputs to the customer and expressly permits research, derivative products and model training subject to law and terms. Third-party rights remain. No general output-publication prohibition found. |
| Moonshot | [Kimi OpenPlatform Terms](https://moonshot-ai.gitbook.io/moonshot-ai/terms-and-agreement/terms-of-service-for-kimi-openplatform), sections 3 and 4 | Does not claim ownership of inputs or outputs. No blanket redistribution prohibition found. Preserve applied AI identification marks; competing products require authorization. This is a non-ownership statement rather than an express assignment or unrestricted redistribution licence. |
| TypeSafe | [Master Customer Agreement](https://typesafe.ai/legal/mca), sections 2.3(b), 4.2, 14 and 16.4, updated 2026-09-23; [Acceptable Use Policy](https://typesafe.ai/legal/acceptable-use-policy) | Assigns its rights, if any, in outputs to the customer. No explicit general output- or benchmark-publication ban found. Distillation, imitation training and facilitating competing products are prohibited. The agreement separately treats customer fees and all pricing information as confidential, expressly notwithstanding the public-information exclusion; publicity and announcing the contractual relationship are restricted. These conditions require separate treatment. |


### Cost disclosure and publication note

TypeSafe cost and pricing figures are omitted because of the confidentiality provisions in its Master Customer Agreement, section 14. Overall totals that would reveal those figures are also omitted. The omission does not affect TypeSafe ratings or analysis. Costs for the other providers are estimates, not invoices. The provider table records separate publicity and confidentiality qualifications; ownership of outputs does not establish unrestricted publication or downstream training rights. These qualifications should be reviewed before public release.
