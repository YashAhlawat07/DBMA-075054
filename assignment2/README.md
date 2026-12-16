# Assignment 2 — Two Business Problems, Analysed With Queries

**Student:** Yash Ahlawat · 075054 · PGDM–BDA, FORE  
**Status:** MongoDB Atlas execution and initial validation completed; findings/recommendations and final report remain.

## Dataset
F1DB Formula 1 Database, release v2026.23.0, CC BY 4.0. Source: https://github.com/f1db/f1db. The processed 2015–2026 subset is available in [the companion F1 analytics repository](https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics), `data/processed/2015-2026/`.

The live Atlas database `F1_analytics_2015-2026` contains nine collections and 27,848 documents: drivers (59), constructors (23), circuits (33), races (256), race_results (5,207), qualifying_results (5,190), pit_stops (9,117), driver_standings (5,364), constructor_standings (2,599).

One `race_results` document represents one driver's entry/result in one Grand Prix. Records are connected using `raceId`, `driverId` and `constructorId`; reference names are joined with `$lookup`.

## BP1 — Constructor Reliability Risk
**Stakeholder:** Constructor team principal / reliability engineering manager.  
**Decision:** Identify constructor operations with elevated non-finish risk for further reliability investigation.  
**Population:** Grand Prix race starts, 2015–2026. DNS and DNP are excluded from the start denominator.  
**Metric:** DNF rate = DNF count / actual starts × 100. Classified-finish rate, DSQ and NC are reported separately. Overall constructor comparison requires at least 100 starts; constructor-season comparison requires at least 20 starts.

## BP2 — Dependence on the Leading Driver
**Stakeholder:** Constructor team principal / sporting director.  
**Decision:** Assess whether a constructor's Grand Prix points contribution is concentrated in one driver or distributed across its line-up.  
**Population:** Constructor-driver Grand Prix entries grouped by season, 2015–2026.  
**Metric:** Leading-driver points share = highest participating driver's GP points / constructor's total GP points × 100. A participating driver must have at least one actual start. Also report team starts, driver count and points gap. Retain constructor-seasons with at least 30 starts and at least two participating drivers.

The problems support distinct decisions: BP1 concerns race completion/reliability; BP2 concerns distribution of points contribution.

## Execution and outputs
The three pipelines were executed against the live Atlas database on 16 December 2026. Reproducible JSON outputs are in `outputs/`; the validation report records collection counts, data-quality checks, denominators and results.

Run the JSON pipelines in MongoDB Compass Aggregations or mongosh:
1. `queries/BP1_Q1_constructor_reliability.json`
2. `queries/BP1_Q2_constructor_reliability_by_season.json`
3. `queries/BP2_Q1_leading_driver_points_share.json`

The BP2 pipeline was corrected to filter driver groups with zero actual starts before calculating participating-driver counts and points gaps.

## Quality, limitations and interpretation
See [dataset profile and quality evidence](documentation/dataset_profile_and_quality.md) and [MongoDB validation report](documentation/validation_report.md).

- DNF is not the same as DNS, DNP, DSQ or NC.
- Null points are zero only for summation; null finishing positions are not zero.
- `race_results.points` represents Grand Prix points and excludes Sprint points.
- Constructor IDs remain distinct across historical rebrands unless an explicit mapping is justified.
- A DNF is an observed status, not proof of mechanical failure.
- A high leading-driver share is not proof that the other driver underperformed. Car competitiveness, substitutions, strategy and reliability influence results.
- Observational comparisons do not establish causation. The data has no budgets, development spend or engineering telemetry.

## AI-use disclosure
AI-assisted tools helped structure the assignment, draft pipelines and documentation. The student is responsible for executing, checking and explaining every query, metric and conclusion.

## Completion
- [x] Different dataset from Assignment 1
- [x] Source, release, licence and scope documented
- [x] Two distinct business decisions defined
- [x] MongoDB pipelines drafted
- [x] Execute pipelines against MongoDB
- [x] Save real outputs and reconcile counts
- [ ] Complete evidence-based findings and recommendations
- [ ] Prepare final report/submission evidence
- [ ] Submit repository link through LMS
