# Data licences

## Original study material

Copyright 2026 Ricardo Almeida. Original prompts, normalized model answers, and original summary fields are offered under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/legalcode) (CC BY 4.0), to the extent the author holds copyright or database rights. Attribute "Ricardo Almeida, LLM Bias Lab" and link to https://github.com/Ricardodpalmeida/llm-bias-lab. Indicate changes.

This does not assert that every AI-generated rating is copyrightable. It does not license providers' trademarks or third-party rights, or override contractual restrictions on use of model outputs. The provider-terms table is in [methods and data](maps/docs/methods-and-data.md#republishing-model-outputs).

## V-Dem

Coppedge et al. (2026), V-Dem Country-Year Dataset v16, Varieties of Democracy Project. [Source](https://www.v-dem.net/data/the-v-dem-dataset/). Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode).

The extract in maps/experts/vdem_v16_2025_core5.csv retains year 2025, country identifiers, and four unchanged index columns. The expert indices for democracy, press freedom and civil liberties are multiplied by 10 during analysis. Liberal democracy is the secondary democracy series.

In maps/data/results_summary.csv, expert_value, expert_scale and expert_value_alt for V-Dem-based constructs are CC BY-SA 4.0. All V-Dem-derived rows in maps/experts/expert_comparison.csv, expert_gaps.csv and expert_coverage.csv, and derived expert metrics printed by the analysis, retain CC BY-SA 4.0. Other original model-summary columns remain CC BY 4.0. Preserve this distinction when redistributing mixed tables. The gated full V-Dem archive is not included.

## Corruption Perceptions Index

Transparency International, Corruption Perceptions Index 2025. [Source and attribution](https://www.transparency.org/en/cpi/2025). Licensed under [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/legalcode).

maps/experts/cpi_original_scores.csv contains original CPI scores on the unchanged 0-100 scale. The Kosovo join identifier is normalized from KSV to XKX; scores are unchanged. The corruption expert_value column in results_summary.csv also contains original CPI scores. These values retain the CPI licence and are excluded from the author's CC BY 4.0 offer. No rescaled CPI values are distributed. The comparison code rescales only in memory to calculate gaps and correlations; those original study calculations may be shared.

## Other sources

The country-list provenance is recorded in maps/inputs/sources.md. UN source names and identifiers retain any applicable source rights; the short prompt names and experiment design are original study material. Natural Earth geographic data is public domain and is credited for the accompanying map; no geographic dataset is bundled here. The map images in assets/ are rendered from the study data and Natural Earth geometry and are offered under CC BY 4.0.

## Cost disclosure

TypeSafe cost and pricing figures, including totals that would reveal them, are omitted under its contractual confidentiality provisions. The TypeSafe answers remain included. Other cost figures are estimates derived from the recorded runs, not invoices.
