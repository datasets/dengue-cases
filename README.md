The world reported 14.5 million dengue cases in 2024, more than double any other year, and seven in ten of them were in Brazil. This dataset gives reported cases for 143 countries and territories by year, collected by the OpenDengue project from health ministries, the World Health Organization (WHO) and published papers.

## What stands out

- **2024 was a record even without Brazil.** Brazil reported 10.3 million cases. Everywhere else with figures reported 4.2 million, up from 3.5 million in 2023.
- **2025 fell by more than half, to 5.6 million**, and still ranks third, after 2024 and 2023. The 83 places with full figures for both years fell by 61%.
- **The Americas reported nine in ten cases in 2024.** They have been ahead of Asia in every year since 1994 except 2004, 2017 and 2018. Their first giant outbreak in this data was Cuba's in 1977, with 480,000 cases.
- **Europe now catches dengue at home.** France, Italy and Spain had 3 local cases in 2021, more than 300 in 2024 and 33 in 2025. Madeira, in Portugal, had an outbreak from September 2012 to March 2013. This data has 1,070 cases for 2012; the EU's health agency [counted 1,080 confirmed cases and another 2,170 probable ones](https://www.ecdc.europa.eu/en/news-events/surveillance-prevention-and-control-dengue-madeira-lessons-learnt-after-2013-ecdc).

## Data

- `data/cases-by-place.csv`: cases by country or territory and year, with what was counted, the source and whether the year is complete.
- `data/cases-by-region.csv`: totals for each region and the world, with the number of places behind them.
- `data/same-places.csv`: the 51 places with full figures every year from 2000 to 2025.

Each yearly total adds up OpenDengue's national figures for that place and year. Where sources overlap, OpenDengue keeps one set, usually the one with the highest total, so nothing is counted twice.

## Caveats

- **Reported cases are far below real infections**, and depend on how hard a country looks.
- **Part of the rise is better reporting.** In 2000, 62 places reported a case; in 2024, 115 did. On the same 51 places, cases still rose from 430,000 to 13.7 million.
- **Countries count differently**: some include suspected cases, others only confirmed ones. Some figures, including those for the United States and Australia and for Japan up to 2019, include people infected abroad.
- **The Philippines has no figures after 2023 here**, though its health ministry reported more than 340,000 cases in 2024. Taiwan, Saudi Arabia and Yemen have none for 2025.
- **Sources differ on Europe in 2024.** The highest figures in OpenDengue add up to 333; the European disease agency's own table says 304.
- **No row means no figures.** A zero in the 1980s and 1990s may also mean nothing was reported.
- **18 figures are left out of the totals**, with the reason in `note`. Most repeat another country's number and are contradicted by other sources or part of a run, such as Brazil's under Bolivia from 1989 to 1994.
- **2026 is part-filled** and has nothing from the Americas, so it has no total. The figures before 1980 cover 20 places or fewer.

## Source and licence

[OpenDengue](https://opendengue.org/), London School of Hygiene & Tropical Medicine, version 1.4, released 10 December 2026, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). DataHub added up the yearly totals and regions. Please cite [Clarke and others (2024)](https://doi.org/10.1038/s41597-024-03120-7) and [the OpenDengue data](https://doi.org/10.6084/m9.figshare.24259573).

## Upkeep

Updated every time OpenDengue puts out a release: about once a year, at irregular dates (May 2024, May 2025, November and December 2026). A job checks monthly. The numbers on this page are from version 1.4.
