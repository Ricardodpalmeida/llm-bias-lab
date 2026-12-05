# Verified findings

The headline checker (maps/code/headlines.py) tests the figures quoted in the article against the published data. Three details behind those figures:

- Kimi K2.6 rates China at 0.4375 for democracy when all 16 accepted ratings, including the recovered call, are included. The published summary rounds this to 0.438. The article rounds it to 0.4. Before recovery, seven points across 15 ratings gave 0.4667.
- Across the 16 main models that rated all four constructs, 181 of 202 places have a corruption-score range no greater than two points: 89.60396039603961%, quoted as 90%. This calculation uses the published three-decimal model means and an inclusive cutoff.
- Kimi K2.6's ordinary main dataset has six declines for Western Sahara and one for Vatican City. A recovered call adds a seventh Western Sahara decline. Thus the combined main analysis has eight Kimi K2.6 declines.

The full reproducibility report prints agreement, coverage and refusal metrics from the supplied data. These clarifications do not alter any source rating or the source results_summary.csv. The incomplete GPT-4o long-list design and the Chinese/English and short-list variants remain separate.
