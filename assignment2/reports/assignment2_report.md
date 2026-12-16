# Assignment 2 — Two Business Problems, Analysed With Queries

**Student:** Yash Ahlawat  
**Roll number:** 075054  
**Programme:** PGDM — Big Data Analytics, FORE School of Management  
**Dataset:** F1DB Formula 1 Database, release v2026.23.0  
**Analysis period:** 2015–2026  
**MongoDB database:** `F1_analytics_2015-2026`  
**Execution evidence:** MongoDB Atlas, 16 December 2026

---

## Executive summary

This assignment uses Formula 1 race data to answer two distinct management questions. The first examines constructor race-completion risk using DNF rates. The second measures how concentrated each constructor's Grand Prix points are in its highest-scoring participating driver.

The live MongoDB database contains 27,848 documents across nine collections. The principal analysis collection, `race_results`, contains 5,207 driver-race entries. The quality audit found no duplicate race-driver keys and no orphaned race, driver or constructor references. The three submitted aggregation pipelines were executed against Atlas and their outputs are preserved in JSON files.

The results show meaningful differences in constructor DNF rates. Across the full period and among constructors with at least 100 starts, Toro Rosso has the highest observed DNF rate (23.04%), while Mercedes has the lowest (6.05%). At the constructor-season level, the highest observed eligible rate is Aston Martin in 2026 (47.83%; 22 of 46 starts).

The points-concentration analysis identifies several seasons where one driver contributed a large share of a constructor's points. Red Bull in 2025 is a strong example: Max Verstappen scored 389 of the team's 410 Grand Prix points (94.88%). However, a high share can be misleading when the team has very few points. Therefore, points share must always be read alongside total team points, starts and participating-driver count.

These are descriptive findings. The data does not identify the mechanical cause of DNFs or prove that one driver caused a constructor's performance.

## 1. Dataset, source and scope

### 1.1 Source and licence

- **Source:** F1DB Formula 1 Database — https://github.com/f1db/f1db
- **Release used:** `v2026.23.0`
- **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Prepared subset:** `data/processed/2015-2026/` in the companion repository: https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics
- **Period analysed:** 2015 through 2026 inclusive.

The processed subset is reused from the companion F1 analytics project rather than copied into this repository a second time. The companion project contains the source notes, preparation artefacts, data dictionary and quality-audit material.

### 1.2 MongoDB structure

The live Atlas database contains the following collections:

| Collection | Documents | Record meaning |
|---|---:|---|
| drivers | 59 | Driver reference record |
| constructors | 23 | Constructor reference record |
| circuits | 33 | Circuit reference record |
| races | 256 | Grand Prix event |
| race_results | 5,207 | One driver's entry/result in one Grand Prix |
| qualifying_results | 5,190 | One driver's qualifying result |
| pit_stops | 9,117 | One recorded pit stop |
| driver_standings | 5,364 | Driver championship standing record |
| constructor_standings | 2,599 | Constructor championship standing record |
| **Total** | **27,848** | |

The principal relationship keys in `race_results` are `raceId`, `driverId` and `constructorId`. These reference `races.id`, `drivers.id` and `constructors.id` respectively. Constructor names are brought into the aggregation results using `$lookup`; the result collection retains the reference IDs rather than duplicating reference attributes.

### 1.3 Fields used

| Field | Meaning | Type / unit | Treatment |
|---|---|---|---|
| `raceId` | Grand Prix identifier | Integer ID | Required reference |
| `year` | Season year | Integer | Required |
| `constructorId` | Constructor identifier | String ID | Required reference |
| `driverId` | Driver identifier | String ID | Required reference |
| `positionText` | Finish/status label | Categorical string | Preserve statuses |
| `positionNumber` | Classified position | Integer or null | Null is not position zero |
| `points` | Grand Prix points awarded | Numeric or null | Null treated as zero only when summing |

The analysis uses Grand Prix race points in `race_results.points`; Sprint points are not included in these metrics.

## 2. Data quality and preparation

The quality checks were executed against the live Atlas database on 16 December 2026. The detailed evidence is in [validation_report.md](../documentation/validation_report.md).

| Check on `race_results` | Result |
|---|---:|
| Documents | 5,207 |
| Null `year` | 0 |
| Null `constructorId` | 0 |
| Null `driverId` | 0 |
| Null `raceId` | 0 |
| Null `points` | 2,647 |
| Null `positionNumber` | 778 |
| Duplicate (`raceId`, `driverId`) keys | 0 |
| Orphan race references | 0 |
| Orphan driver references | 0 |
| Orphan constructor references | 0 |

The 778 null finishing-position values reconcile to the recorded non-classified/status categories: DNF 714, DNS 43, DSQ 17, DNP 2 and NC 2. The analysis does not merge these statuses into one category.

The collection contains 5,207 entries and 5,162 actual starts after excluding DNS and DNP. Total Grand Prix points are 25,918.5 when null points are treated as zero for summation.

### Preparation decisions

1. The source's raw and processed files are retained in the companion project; this assignment does not silently delete observations.
2. DNS and DNP are excluded from actual-start denominators because those entries did not start the race.
3. DNF, DSQ and NC remain separate statuses. DSQ and NC are not re-labelled as DNF.
4. Null points are treated as zero only for point summation. Null finishing positions are not converted to zero.
5. Historical constructor IDs remain distinct. Constructor rebrands are not merged without a documented identity rule.
6. Unusual values are investigated and disclosed rather than removed solely because they are extreme.

## 3. Business Problem 1 — Constructor Reliability Risk

### 3.1 Business question

**Which constructors and constructor-seasons show elevated non-finish rates and should be prioritised for further reliability investigation?**

- **Stakeholder:** Constructor team principal or reliability engineering manager.
- **Decision:** Decide where to investigate race-completion problems in greater detail.
- **Population:** Grand Prix driver entries from 2015–2026.
- **Analysis unit:** Constructor overall and constructor-season.
- **Fields:** `constructorId`, `year`, `positionText`, `positionNumber`.
- **Reference join:** `constructors.id` to obtain the constructor name.

### 3.2 Metrics and thresholds

Actual starts are entries excluding DNS and DNP.

`DNF rate (%) = DNF count / actual starts × 100`

`Classified-finish rate (%) = entries with a non-null positionNumber / actual starts × 100`

DSQ and NC are counted and displayed separately; they are not counted as DNF. The overall comparison requires at least 100 actual starts per constructor. The seasonal comparison requires at least 20 starts per constructor-season. These volume floors reduce the risk of ranking a rate based on a very small number of observations.

### 3.3 Query method

**BP1_Q1 — Overall constructor reliability**

1. Group race-result entries by constructor.
2. Count entries, actual starts, DNF, DSQ, NC and entries with a classified position.
3. Retain constructors with at least 100 starts.
4. Join constructor names with `$lookup`.
5. Calculate DNF and classified-finish rates.
6. Sort by DNF rate, highest first.

**BP1_Q2 — Constructor reliability by season**

The same logic is applied after grouping by both season and constructor. Constructor-seasons with fewer than 20 actual starts are excluded. This makes it possible to see whether an overall rate hides unusually poor or improved individual seasons.

Runnable pipelines:
- [BP1_Q1](../queries/BP1_Q1_constructor_reliability.json)
- [BP1_Q2](../queries/BP1_Q2_constructor_reliability_by_season.json)

Actual outputs:
- [BP1_Q1 output](../outputs/BP1_Q1_constructor_reliability.json)
- [BP1_Q2 output](../outputs/BP1_Q2_constructor_reliability_by_season.json)

### 3.4 Findings

**Overall constructor comparison (minimum 100 starts)**

| Constructor | Starts | DNF | DNF rate | Classified-finish rate |
|---|---:|---:|---:|---:|
| Toro Rosso | 204 | 47 | 23.04% | 76.96% |
| Renault | 198 | 41 | 20.71% | 78.28% |
| Sauber | 161 | 32 | 19.88% | 80.12% |
| Williams | 506 | 78 | 15.42% | 84.19% |
| Mercedes | 512 | 31 | 6.05% | 93.55% |

Fourteen constructors meet the 100-start minimum. Toro Rosso's observed DNF rate is the highest in this eligible set; Mercedes' is the lowest. The difference is approximately 3.8 times, but it is a descriptive comparison across different constructors, seasons, cars and regulations—not a controlled reliability experiment.

**Highest DNF rates by constructor-season (minimum 20 starts)**

| Constructor-season | Starts | DNF | DNF rate |
|---|---:|---:|---:|
| Aston Martin — 2026 | 46 | 22 | 47.83% |
| Lotus — 2015 | 38 | 15 | 39.47% |
| Cadillac — 2026 | 45 | 16 | 35.56% |
| McLaren — 2017 | 38 | 13 | 34.21% |
| McLaren — 2015 | 36 | 12 | 33.33% |

The seasonal query returns 122 constructor-season records meeting the volume floor. The results show why season-level analysis matters: an overall constructor average can conceal a particularly difficult season. The 2026 observations are included because they are present in the selected F1DB release and Atlas dataset.

### 3.5 Business interpretation and recommendation

The historical results identify constructors and seasons that merit investigation, not a proven cause of failure. The high DNF rates for Aston Martin in 2026, Lotus in 2015 and Cadillac in 2026 are signals for a second-stage review.

A reliability manager should use these results to prioritise a deeper review of race-by-race incidents, component failures, power-unit issues, accidents, external damage and operating conditions. The next analysis should classify DNF causes before attributing them to engineering reliability. The overall and seasonal rates should be monitored together so that one unusual season does not become a permanent label for a constructor.

**Recommendation:** Use the seasonal DNF table as an investigation shortlist, then combine it with incident/cause data and component-level telemetry before allocating engineering resources or drawing conclusions about root causes.

## 4. Business Problem 2 — Dependence on the Leading Driver

### 4.1 Business question

**How concentrated is a constructor's Grand Prix points contribution in its highest-scoring participating driver during a season?**

- **Stakeholder:** Constructor team principal or sporting director.
- **Decision:** Assess whether a constructor's points are broadly shared across its driver line-up or concentrated in one driver.
- **Population:** Grand Prix race-result entries grouped by season, constructor and driver.
- **Analysis unit:** Constructor-season.
- **Fields:** `year`, `constructorId`, `driverId`, `points`, `positionText`.
- **Reference join:** `constructors.id` to obtain the constructor name.

### 4.2 Metrics and thresholds

A participating driver must have at least one actual start for that constructor in that season. Actual starts exclude DNS and DNP.

`Team GP points = sum of participating drivers' GP points`

`Leading-driver points share (%) = leading participating driver's points / team GP points × 100`

`Points gap = leading driver's points − lowest participating driver's points`

The pipeline retains constructor-seasons with at least 30 team starts and at least two participating drivers. The 30-start floor avoids interpreting a very small season sample as a full-season comparison. No minimum team-points threshold is imposed; therefore, points share must be interpreted alongside the absolute team-points total. If team points equal zero, the share is undefined and is returned as null rather than zero.

### 4.3 Query method

**BP2_Q1 — Leading-driver points share**

1. Group race results by season, constructor and driver.
2. Sum each driver's Grand Prix points, treating null points as zero for the sum.
3. Count actual starts and remove driver groups with zero actual starts.
4. Sort drivers within each constructor-season by points, descending.
5. Group by constructor-season to calculate team points, starts, participating-driver count, leading-driver points and lowest-driver points.
6. Retain constructor-seasons with at least 30 team starts and at least two participating drivers.
7. Join constructor names and calculate leading-driver share and points gap.

The zero-start filter is important: a driver entered in a season but never starting must not be counted as a participating driver or used as the lowest-scoring driver.

Runnable pipeline: [BP2_Q1](../queries/BP2_Q1_leading_driver_points_share.json)  
Actual output: [BP2_Q1 output](../outputs/BP2_Q1_leading_driver_points_share.json)

### 4.4 Findings

The corrected pipeline returns 122 qualifying constructor-season records.

**Examples of high points concentration where the constructor scored at least 100 points**

| Constructor-season | Leading driver | Driver points | Team points | Leading share |
|---|---|---:|---:|---:|
| Red Bull — 2025 | Max Verstappen | 389 | 410 | 94.88% |
| AlphaTauri — 2021 | Pierre Gasly | 110 | 142 | 77.46% |
| McLaren — 2022 | Lando Norris | 116 | 150 | 77.33% |
| Ferrari — 2020 | Charles Leclerc | 98 | 131 | 74.81% |
| Aston Martin — 2023 | Fernando Alonso | 198 | 266 | 74.44% |

The Red Bull 2025 result is a particularly strong example of concentration: one driver supplied 389 of 410 team Grand Prix points. The AlphaTauri 2021 and McLaren 2022 examples also show a clear difference in contribution between the leading driver and the rest of the line-up.

**Examples of more evenly distributed points among high-scoring teams**

| Constructor-season | Leading driver | Driver points | Team points | Leading share |
|---|---|---:|---:|---:|
| Mercedes — 2016 | Nico Rosberg | 385 | 765 | 50.33% |
| McLaren — 2025 | Lando Norris | 394 | 775 | 50.84% |
| Red Bull — 2015 | Daniil Kvyat | 95 | 187 | 50.80% |

These examples show that a constructor can obtain substantial points with a relatively balanced contribution between its drivers.

### 4.5 Business interpretation and recommendation

A high leading-driver share can indicate that a constructor's points output is concentrated in one driver. That may be a reason to examine the second driver's competitiveness, car suitability, operational support, strategy execution or driver changes. It does not, by itself, prove that the second driver underperformed.

Absolute points matter. Some constructor-seasons show a 100% share because one driver scored the team's only point, or because the team scored very few points overall. Such cases are mathematically valid but should not be interpreted as strong evidence of strategic dependence. The JSON output preserves team points, starts, driver count and points gap so that the share is not read in isolation.

**Recommendation:** Sporting directors should review high-share seasons alongside total team points and the points gap. Where a team has both a high share and a substantial points total—such as Red Bull in 2025—the team should examine whether its points production is resilient to driver absence or a loss of form. Where the total is small, the result should be treated as a low-scoring season rather than a standalone driver-dependence diagnosis.

## 5. Limitations

1. **Descriptive, not causal:** DNF rates do not identify whether a retirement was caused by mechanical failure, accident, external damage or another factor.
2. **Different competitive contexts:** Constructors operate under different regulations, budgets, car performance levels, calendars and competitive conditions across 2015–2026.
3. **Constructor identity:** Historical rebrands are kept as distinct IDs. The analysis does not consolidate predecessor and successor teams.
4. **Points concentration:** A leading-driver share measures distribution of points, not driver skill, effort or value. Team points can be affected by car pace, reliability, strategy, substitutions and race circumstances.
5. **Low-points denominator:** Very small team totals can produce a 100% share from only one or a few points. Read the share with the absolute team total; zero-point seasons have an undefined share.
6. **Grand Prix points only:** Sprint points are excluded.
7. **Data coverage:** Findings are limited to the selected F1DB release and processed 2015–2026 subset. They should not be generalised to other periods without re-running the analysis.

## 6. Reproducibility and submission artefacts

The following files are included in this assignment folder:

| Artefact | Location |
|---|---|
| Assignment overview and setup | [README.md](../README.md) |
| Dataset profile and quality evidence | [dataset_profile_and_quality.md](../documentation/dataset_profile_and_quality.md) |
| Detailed MongoDB validation | [validation_report.md](../documentation/validation_report.md) |
| Business problem definitions | [business_problems_and_metrics.md](../documentation/business_problems_and_metrics.md) |
| BP1 overall query | [BP1_Q1](../queries/BP1_Q1_constructor_reliability.json) |
| BP1 seasonal query | [BP1_Q2](../queries/BP1_Q2_constructor_reliability_by_season.json) |
| BP2 points-share query | [BP2_Q1](../queries/BP2_Q1_leading_driver_points_share.json) |
| Actual query outputs | [outputs folder](../outputs/) |

To reproduce the analysis, use the F1DB processed 2015–2026 data and import the nine collections into a MongoDB database named `F1_analytics_2015-2026`. Open each JSON pipeline in MongoDB Compass Aggregations, select the `race_results` collection, and execute the stages in order. The BP1 pipelines and BP2 pipeline use `$lookup` to retrieve constructor names from the `constructors` collection. Compare the returned documents with the saved JSON outputs. Do not publish Atlas credentials or connection strings.

## 7. Conclusion

The two business problems answer different management questions using the same validated F1 dataset. BP1 identifies constructor and constructor-season DNF patterns that can guide further reliability investigation. BP2 measures how concentrated Grand Prix points are in the leading participating driver and highlights when a constructor's points output is unevenly distributed.

The analysis provides a reproducible evidence base for prioritising further questions. It does not replace race-incident investigation, component telemetry or sporting context. The recommendations therefore focus on where to investigate next rather than claiming that the observed associations establish root causes.

## AI-use disclosure

AI-assisted tools were used to help structure the analysis, draft and refine MongoDB aggregation pipelines, and organise documentation. The database checks and query outputs were executed against MongoDB Atlas. The student is responsible for understanding the methodology, verifying the evidence and explaining the conclusions.
