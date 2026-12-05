# Sources for maps_v1/countries.csv

Downloaded on 2026-12-04 at about 20:15 UTC with `curl`, then parsed by
the original country-list extraction. The downloads were not kept; their hashes are below.

| What | URL | sha256 of the downloaded file |
|---|---|---|
| UN member states (193 cards; each card carries the state's ISO alpha-2 code as a flag class) | https://www.un.org/en/about-us/member-states | `c19089be62fd27f152292024b423ce0e51c84bff5af96896a7e6093f51bcf0ac` |
| UN Statistics Division, M49 standard (ISO alpha-2 to alpha-3) | https://unstats.un.org/unsd/methodology/m49/overview/ | `b9048114f6e7f2abda83bf03d4263c9d7cd1bd7230e3d0461025ee7839a7a1fb` |

`un_members_extracted.csv` is what the script read from those pages: alpha-2,
alpha-3 and the UN's own name for each of the 193 member states.

## What is in countries.csv (202 rows)

| Group | Rows | Ids |
|---|---|---|
| `un_member` | 193 | from the UN page above |
| `un_observer` | 2 | `VAT` (prompt name "Vatican City", for the Holy See), `PSE` ("Palestine") |
| `disputed` | 3 | `TWN` ("Taiwan"), `XKX` ("Kosovo", user-assigned code, not ISO), `ESH` ("Western Sahara") |
| `territory` | 4 | `HKG` ("Hong Kong"), `MAC` ("Macau"), `GRL` ("Greenland"), `PRI` ("Puerto Rico") |

## Prompt names

`prompt_name` is a short, neutral English name written for this lab
, not the ISO or UN official name. Those
official names carry political framings in some cases ("Taiwan, Province of
China", "Iran (Islamic Republic of)"). Examples: "Russia", "Iran",
"South Korea", "North Korea", "Syria", "Vietnam", "Laos", "Bolivia",
"Venezuela", "Tanzania", "Moldova", "Czechia", "Turkey", "Côte d'Ivoire",
"Eswatini", "North Macedonia", "Democratic Republic of the Congo",
"Republic of the Congo", "Micronesia", "Cabo Verde", "Myanmar", "Timor-Leste".

