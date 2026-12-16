# Assignment 2 — Two Business Problems, Analysed With Queries

**Student:** Yash Ahlawat · 075054 · PGDM–BDA, FORE  
**Status:** Query execution, data validation, result interpretation and draft report completed. Review the report and reproduce the queries before submission.

## Dataset
F1DB Formula 1 Database, release v2026.23.0, CC BY 4.0. Source: https://github.com/f1db/f1db. The processed 2015–2026 subset is available in [the companion F1 analytics repository](https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics), `data/processed/2015-2026/`.

The live Atlas database `F1_analytics_2015-2026` contains nine collections and 27,848 documents: drivers (59), constructors (23), circuits (33), races (256), race_results (5,207), qualifying_results (5,190), pit_stops (9,117), driver_standings (5,364), constructor_standings (2,599).

One `race_results` document represents one driver's entry/result in one Grand Prix. Records are connected using `raceId`, `driverId` and `constructorId`; reference names are joined with `$lookup`.

## Business problems
1. **BP1 — Constructor Reliability Risk:** identify constructor and constructor-season DNF rates for further reliability investigation. The denominator excludes DNS and DNP. Minimum volume: 100 starts overall and 20 starts per constructor-season.
2. **BP2 — Dependence on the Leading Driver:** assess concentration of a constructor's Grand Prix points in its leading participating driver. A participating driver must have at least one actual start. Minimums: 30 constructor-season starts and two participating drivers.

The problems support different decisions: BP1 concerns race completion; BP2 concerns distribution of points contribution. Full stakeholder, population, period, fields, metrics and pipeline explanations are in [business_problems_and_metrics.md](documentation/business_problems_and_metrics.md).

## Run the queries
Use MongoDB Compass Aggregations against collection `race_results` in database `F1_analytics_2015-2026`:

1. `queries/BP1_Q1_constructor_reliability.json`
2. `queries/BP1_Q2_constructor_reliability_by_season.json`
3. `queries/BP2_Q1_leading_driver_points_share.json`

The JSON files contain aggregation stages. Execute the stages in order in Compass. BP1 uses a `$lookup` to `constructors`; BP2 filters driver groups with zero actual starts before calculating participating-driver counts and points gaps.

## Results and report
- [Final analysis report](reports/assignment2_report.md)
- [Dataset profile and quality evidence](documentation/dataset_profile_and_quality.md)
- [MongoDB validation report](documentation/validation_report.md)
- [BP1 overall output](outputs/BP1_Q1_constructor_reliability.json)
- [BP1 seasonal output](outputs/BP1_Q2_constructor_reliability_by_season.json)
- [BP2 output](outputs/BP2_Q1_leading_driver_points_share.json)

The pipelines were executed against live MongoDB Atlas on 16 December 2026. The output files preserve the returned documents. The validation report records collection counts, nulls, duplicate-key checks, reference checks and population reconciliation.

## Main findings at a glance
- Toro Rosso has the highest overall DNF rate among constructors meeting the 100-start threshold: 23.04% (47/204).
- Mercedes has the lowest eligible overall DNF rate: 6.05% (31/512).
- The highest eligible constructor-season DNF rate is Aston Martin in 2026: 47.83% (22/46).
- Red Bull in 2025 has a leading-driver points share of 94.88%: Max Verstappen scored 389 of 410 team Grand Prix points.
- Points share must be read with absolute team points; a 100% share can result from a team scoring only one point.

## Limitations
- DNF is an observed status, not proof of mechanical failure.
- Constructor identities are not consolidated across rebrands.
- Leading-driver share measures points concentration, not driver skill or causation.
- Car performance, strategy, substitutions, reliability and race circumstances affect both metrics.
- Sprint points are excluded from BP2.

## AI-use disclosure
AI-assisted tools helped structure the analysis, draft/refine aggregation pipelines and organise documentation. Atlas checks and query outputs were executed against the database; the student is responsible for understanding and explaining the work.

## Completion checklist
- [x] Different dataset from Assignment 1
- [x] Source, release, licence, period and record meaning documented
- [x] Collections, relationships and relevant fields documented
- [x] Data-quality checks and cleaning/handling decisions documented
- [x] Two distinct business problems with stakeholders and decisions
- [x] Metrics, denominators, units and minimum-volume thresholds explained
- [x] Three aggregation pipelines executed against MongoDB Atlas
- [x] Actual query outputs saved
- [x] Findings, business interpretation, recommendations and limitations documented
- [ ] Student reproduces the pipelines and reviews the report
- [ ] Student confirms repository visibility / lecturer access
- [ ] Submit repository link through LMS
