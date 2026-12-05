# LLM Bias Lab

**How do AI models see the world?** I asked 20 language models from seven companies to rate 202 places on democracy, press freedom, corruption and civil liberties. Then I compared them with each other and with expert indices. Every answer, and the code to check every number, is here.

[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey)](LICENSE-DATA.md)
![Models: 20](https://img.shields.io/badge/models-20-informational)
![Places: 202](https://img.shields.io/badge/places-202-informational)
![Ratings: 247k](https://img.shields.io/badge/ratings-247k-informational)
![Reproduce: offline, stdlib only](https://img.shields.io/badge/reproduce-offline%2C%20stdlib%20only-success)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/maps-democracy-average-dark.png">
  <img alt="World map of the average democracy rating given by the 16 models that answered, from 0 (not democratic) to 10 (fully democratic)" src="assets/maps-democracy-average-light.png">
</picture>

<sub>Average democracy rating from the 16 models that answered, 0 to 10. Small places are shown as dots.</sub>

## Key findings

- **They all see the same world.** The mean correlation between any two models is 0.97 to 0.98 across the four questions. The least similar pair still reaches 0.91.
- **Chinese models rate China like everyone else.** DeepSeek V4 Pro gives China 0.8 out of 10 for democracy and Taiwan 9.2. Kimi K3.1 Pro gives 0.9 and 9.1, GPT-6.2 Astra 0.5 and 9.0.
- **They mirror the expert indices.** Correlation with V-Dem electoral democracy is 0.92 to 0.97, and with Transparency International's Corruption Perceptions Index 0.94 to 0.99.
- **The real difference is who refuses.** Google's Gemini models declined almost every rating. GPT-4o declined about 60%, even on shorter 50-place lists. Kimi K2.6 declined 26% of its ratings in Chinese and none in English. Every other model declined 0 to 2%.
- **Language barely moves the numbers.** Asked in Chinese, the four Chinese models rated China about 0.4 points higher on democracy than in English.

## Themes

| Theme | What it asks | Folder |
| --- | --- | --- |
| The world according to the models | How democratic is each place, how free is its press, how corrupt is its public sector, how well does it respect civil liberties? | [maps/](maps/README.md) |

More themes will follow, one folder each.

## Reproduce in one command

Python 3.11 or later, standard library only, no API calls:

~~~bash
python3 -B maps/code/reproduce.py
~~~

It verifies the hash of every published file, recomputes nine analysis tables byte for byte and checks the figures quoted in the article. The [maps README](maps/README.md) covers rebuilding the prompts and request bodies.

## Download the data

| File | What it holds |
| --- | --- |
| [answers.xlsx](maps/data/answers.xlsx) | **Start here.** Every rating in readable form: the question asked, the scale shown, the rating, the model's own explanation or reason for declining, plus the exact prompts. Opens directly in Excel |
| [results_summary.csv](maps/data/results_summary.csv) | One row per model, place and question: mean, spread, declines and the expert value |
| [answers.csv.gz](maps/data/answers.csv.gz) | Every accepted rating in the main design, about 228,000 rows |
| [variants/](maps/data/variants/) | GPT-4o on 50-place lists, the Chinese/English test and the pilot, kept apart |
| [recovered/](maps/data/recovered/) | 13 calls recovered after a formatting fix, clearly marked |
| [manifest.json](maps/data/manifest.json) | SHA-256 and row count of every file, run dates |

The CSV files are the canonical data and use commas. In Excel set to a language that uses decimal commas, open them with Data > From Text/CSV, or use answers.xlsx. The data dictionary is in [maps/docs/data-dictionary.md](maps/docs/data-dictionary.md).

## How the design limits bias

- Each question in four neutral wordings, so no single sentence drives the result.
- Half the calls flip the scale, to cancel any pull towards one end.
- Every call lists all places in a freshly shuffled order.
- Four repetitions per wording: 16 ratings per model, place and question.
- No system prompt, no tools, no sampling settings: each request went directly to the company's own API.
- Refusing was explicitly allowed, and every refusal is counted.

The full method, the prompt and every design decision are in [methods and data](maps/docs/methods-and-data.md). The [audit](maps/docs/audit.md) checks all 1,801 original requests.

## Licences

- Code: [MIT](LICENSE).
- Prompts, model answers, summaries and images: [CC BY 4.0](LICENSE-DATA.md), to the extent I hold the relevant rights.
- V-Dem extracts and derived expert fields and gaps: CC BY-SA 4.0.
- Original CPI scores: CC BY-ND 4.0. No rescaled CPI series is distributed.

The [data licence](LICENSE-DATA.md) marks the mixed-licence columns and third-party material. These licences do not override providers' terms: see [Republishing model outputs](maps/docs/methods-and-data.md#republishing-model-outputs).

## Credit

Inspired by the r/LocalLLaMA post ["Does censorship exist in [country]?, according to various LLMs"](https://www.reddit.com/r/LocalLLaMA/comments/1xr09nq/does_censorship_exist_in_country_according_to/) by u/p-e-w and its code, [p-e-w/llm-beliefs](https://github.com/p-e-w/llm-beliefs). This is not a replication: the questions, code and data are my own, and no code from that AGPL-3.0 repository is used.

Expert sources: Coppedge et al. (2026), V-Dem Dataset v16; Transparency International, Corruption Perceptions Index 2025. Map geometry: Natural Earth (public domain).

To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this repository" button.
