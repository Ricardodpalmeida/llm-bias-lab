# The world according to the models

The first LLM Bias Lab theme asks how democratic a place is, how free its press is, how corrupt its public sector is, and how well it respects civil liberties. It compares 20 requested model identities from seven providers across 202 places with V-Dem v16 (2025) and the CPI 2025. The article URL will be added when published.

## Design

Chat models receive shuffled lists, four wordings per construct, and four repetitions: two normal and two reversed scales. Decision models return probabilities for independent questions, with both directions and no sampled repetitions. Main summaries contain 19 requested model identities; GPT-4o's incomplete 202-place run remains in the raw normalized data and its short-list results are reported separately. Three requested Gemini identities mostly declined; the returned-id field records the substitution of Gemini 3.8 Flash for requests to Gemini 2.5 Pro.

Read [methods and data](docs/methods-and-data.md), the [data dictionary](docs/data-dictionary.md), and the [original request audit](docs/audit.md). The latter uses undistributed full logs; its findings must not be confused with the offline test below.

## Reproduce the analysis

From the repository root, using Python 3.11 or later:

~~~bash
python3 -B maps/code/reproduce.py
~~~

The command verifies all manifest hashes and row counts, recomputes nine tables in a temporary directory, compares their SHA-256 hashes, calculates headline metrics, checks the article findings, and removes its temporary output. It requires no network access or third-party Python packages. To retain freshly calculated tables:

~~~bash
python3 -B maps/code/analyze.py reproduced
python3 -B maps/code/headlines.py reproduced
~~~

results_summary.csv must match the source-study SHA-256 recorded in data/manifest.json. Hash equality checks formatting and values, including the original CPI scores and V-Dem expert columns. Recovered ratings are included in these tables but remain independently identifiable and separable.

## Rebuild prompts and inspect request bodies

Optional Node.js 24+ tools; installation downloads only the pinned Zod dependency:

~~~bash
npm ci --prefix maps/code --ignore-scripts --no-audit --no-fund
node maps/code/build_maps_v1.mjs
node maps/code/build_maps_v1_split.mjs
node maps/code/build_maps_zh_v1.mjs
node maps/code/request_harness.mjs build openai/gpt-6.2-astra maps/inputs/batches.jsonl 0
node maps/code/request_harness.mjs check-bodies
~~~

The input builders reproduce the complete original input files: 160 long-list chat batches, of which the main study uses repetitions 1-4; 64 decision batches; the split-list batches; and both language variants. Request builders produce the original provider-native body, with no system message, tools or sampling parameters. They do not send requests. For response validation:

~~~bash
node maps/code/request_harness.mjs validate maps/inputs/batches.jsonl 0 response.json
~~~

response.json must contain the answer JSON (or the normalized decision document) for that batch. The exact schema checks place coverage, duplicates, scale values, declines and decision options. A newly collected response is not expected to match the study's stochastic output.

## Files and licences

- inputs/: places, questions, templates, original shuffled batches and model metadata.
- code/: offline analysis, request-body construction and response validation.
- data/answers.csv.gz: accepted main-design ratings, excluding separately supplied recoveries.
- data/recovered/: 13 recovered calls, 2,626 ratings, with recovery rule and source attempt.
- data/variants/: GPT-4o short lists, Chinese/English test and pilot, kept apart.
- data/calls.csv.gz: allowlisted call metadata, including failed attempts, timing and requested/returned identities; no full response logs or bulk reasoning.
- data/manifest.json: hashes, row counts, run dates and non-TypeSafe cost estimates.
- experts/: source extracts, licence provenance, comparisons and gaps. No rescaled CPI series.

[Licence details](../LICENSE-DATA.md) distinguish original material, V-Dem-derived fields and original CPI values. TypeSafe costs and revealing totals are omitted; [the note and provider-terms table](docs/methods-and-data.md#cost-disclosure-and-publication-note) explain why. Publicity qualifications remain for review before public launch. No separate CSV-bucket URL has yet been supplied.

## Draft-note discrepancies

The table reproduction passes independently of the older article notes. The headline checker retains the notes' original expectations and exits 1 if they differ; reproduce.py reports this as draft_article_notes_match=false while still verifying the table hashes. See [verified findings](docs/findings.md) for the two numerical differences and the full recovered-decline count. No ratings are changed to make prose match.
