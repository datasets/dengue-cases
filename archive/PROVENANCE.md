# Provenance

`National_extract_V1_4.zip`: OpenDengue national extract, version 1.4, downloaded unchanged on 23 December 2026 from https://github.com/OpenDengue/master-repo/raw/main/data/releases/V1.4/National_extract_V1_4.zip (User-Agent `DataHub (+https://datahub.io)`). 406,150 bytes, sha256 `adf714230b682c41e20b68bf431072cf27c6db0cbf0480ff522759c80d672ff8`. Release notes: https://github.com/OpenDengue/master-repo/releases/tag/v1.4 (10 December 2026).

Terms, read 23 December 2026 at the foot of https://opendengue.org/: "Content licensed under CC BY 4.0." The site has no robots.txt and no consent notice.

The data descriptor paper (https://doi.org/10.1038/s41597-024-03120-7) says the national extract gives the highest estimate of annual cases for each country, whatever the resolution of the original source. In version 1.4 every place and year has one time resolution and no overlapping periods; `scripts/build.py` checks this on every run.

## Check against published totals

Yearly bulletins of the Pan American Health Organization (PAHO), `https://ais.paho.org/ha_viz/Arbo/Arbo_Bulletin_<year>.asp?env=pri`, read 23 December 2026. OpenDengue takes most of its figures for the Americas from PAHO, so this tests our yearly rule, not PAHO's counts. Differences come from later revisions and from OpenDengue taking the highest source.

| Place | Year | Published | Here | Difference |
|---|---|---|---|---|
| BRA | 2020 | 1,467,142 | 1,467,142 | +0.0% |
| PRY | 2020 | 223,782 | 223,782 | +0.0% |
| MEX | 2020 | 120,639 | 122,985 | +1.9% |
| BOL | 2020 | 111,347 | 111,347 | +0.0% |
| COL | 2020 | 78,979 | 78,979 | +0.0% |
| BRA | 2021 | 975,474 | 975,474 | +0.0% |
| COL | 2021 | 53,334 | 53,334 | +0.0% |
| PER | 2021 | 49,274 | 49,274 | +0.0% |
| MEX | 2021 | 36,742 | 36,742 | +0.0% |
| NIC | 2021 | 36,741 | 36,741 | +0.0% |
| BRA | 2022 | 2,363,490 | 2,363,490 | +0.0% |
| NIC | 2022 | 97,541 | 97,541 | +0.0% |
| PER | 2022 | 72,851 | 72,851 | +0.0% |
| COL | 2022 | 69,497 | 69,497 | +0.0% |
| MEX | 2022 | 59,918 | 59,918 | +0.0% |
| BRA | 2023 | 3,064,739 | 3,064,739 | +0.0% |
| MEX | 2023 | 277,963 | 281,205 | +1.2% |
| PER | 2023 | 256,641 | 256,641 | +0.0% |
| NIC | 2023 | 181,096 | 181,096 | +0.0% |
| BOL | 2023 | 158,744 | 158,744 | +0.0% |
| BRA | 2024 | 10,266,017 | 10,266,017 | +0.0% |
| ARG | 2024 | 581,559 | 581,559 | +0.0% |
| MEX | 2024 | 558,846 | 558,846 | +0.0% |
| COL | 2024 | 320,982 | 320,982 | +0.0% |
| BRA | 2025 | 3,802,091 | 3,842,465 | +1.1% |
| MEX | 2025 | 145,251 | 147,190 | +1.3% |
| COL | 2025 | 125,119 | 125,119 | +0.0% |
| GUY | 2025 | 70,056 | 70,056 | +0.0% |
| GTM | 2025 | 44,654 | 48,278 | +8.1% |
| Americas | 2020 | 2,328,722 | 2,331,068 | +0.1% |
| Americas | 2021 | 1,268,876 | 1,268,955 | +0.0% |
| Americas | 2022 | 2,826,982 | 2,827,345 | +0.0% |
| Americas | 2023 | 4,578,274 | 4,600,541 | +0.5% |
| Americas | 2024 | 13,063,434 | 13,123,232 | +0.5% |
| Americas | 2025 | 4,454,732 | 4,543,349 | +2.0% |

World totals: WHO gives 505,430 for 2000 (here 510,155), 5.2 million for 2019 (5.11 million), 6.5 million for 2023 (6.56 million) and, for 2024, 14,434,584 in its Weekly Epidemiological Record and "over 14.6 million" in its fact sheet (14,507,175). WHO has no full-year total for 2025 that we could find.

Locally caught cases in the EU/EEA, from the European Centre for Disease Prevention and Control (ECDC): 71 in 2022, 130 in 2023 (same here); 304 then 328 in 2024 (333 here: France 85 and Spain 10 from WHO's dashboard, Italy 238 from ECDC's Atlas; ECDC's table has 83, 8 and 213).

## Figures left out of the totals

`DOUBTFUL` in `scripts/build.py` lists 18 figures from the release that stay in `cases-by-place.csv` with a note. Seventeen come from the PAHO yearly file (OpenDengue source `WHOPAHO-ALL-19802024-Y03-00`) and repeat, or nearly repeat, another country's figure, while the other sources in OpenDengue's own `masterDB_V1.4.csv` give zero or a small number. The other is Ecuador in 1988: 420,025, of which 420,000 is a survey estimate of infections in Guayaquil (CDC MMWR, https://www.cdc.gov/mmwr/preview/mmwrhtml/00001411.htm); two other sources give 25 reported cases. We match each on its exact value, so a corrected figure in a later release counts again.
