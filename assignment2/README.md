# Assignment 2 — Two Business Problems, Analysed With Queries

**Student:** Yash Ahlawat  
**Roll number:** 075054  
**Institution:** FORE School of Management  
**Programme:** PGDM (BDA)  
**Status:** Analysis, MongoDB execution, validation and report completed; student review and course submission remain.

**AI-use disclosure:** AI tools were used to assist with research planning, MongoDB aggregation query development, documentation, and report drafting. The student conducted dataset validation and query execution, and checked the reported findings against the MongoDB database outputs.

## Dataset
F1DB Formula 1 Database, maintained by the F1DB contributors, release v2026.23.0, CC BY 4.0. Source: https://github.com/f1db/f1db. The processed 2015–2026 subset is available in [the companion F1 analytics repository](https://github.com/YashAhlawat07/FORE-BDMA-F1-Performance-Analytics), under data/processed/2015-2026/.

The Atlas database F1_analytics_2015-2026 contains nine collections and 27,848 documents. One race_results document represents one driver's entry/result in one Grand Prix. Records connect through raceId, driverId and constructorId; reference names are joined with $lookup.

## Business problems
1. **BP1 — Constructor Reliability Risk:** compare constructor and constructor-season DNF rates. DNS and DNP are excluded from actual-start denominators. Minimum volume: 100 starts overall and 20 per constructor-season.
2. **BP2 — Dependence on the Leading Driver:** measure the share of constructor-season Grand Prix points earned by the leading participating driver. Participation requires at least one actual start. Minimums: 30 team starts and two participating drivers.

Full stakeholders, populations, fields, metrics and pipeline methods are in [business_problems_and_metrics.md](documentation/business_problems_and_metrics.md).

## Run the queries
Use MongoDB Compass Aggregations against race_results in F1_analytics_2015-2026:
1. queries/BP1_Q1_constructor_reliability.json
2. queries/BP1_Q2_constructor_reliability_by_season.json
3. queries/BP2_Q1_leading_driver_points_share.json

**MongoDB Compass import note:** Each query JSON file is a wrapper object containing metadata and a pipeline field. When using **Import Pipeline from Text**, use only the array inside pipeline (not the outer wrapper object). Alternatively, add the pipeline stages manually in Compass.

BP2 excludes driver groups with zero actual starts and uses driver ID as a deterministic tie-breaker for equal points.

## Results and supporting evidence
- [Analysis report](reports/assignment2_report.md)
- [Dataset profile and quality evidence](documentation/dataset_profile_and_quality.md)
- [MongoDB validation report](documentation/validation_report.md)
- [BP1 overall output](outputs/BP1_Q1_constructor_reliability.json)
- [BP1 seasonal output](outputs/BP1_Q2_constructor_reliability_by_season.json)
- [BP2 output](outputs/BP2_Q1_leading_driver_points_share.json)

All three pipelines were re-executed against Atlas on 17 December 2026. Full returned documents are saved in the output files.

## Main findings
- Toro Rosso has the highest eligible overall DNF rate: 23.04% (47/204).
- Mercedes has the lowest eligible overall DNF rate: 6.05% (31/512).
- Aston Martin 2026 has the highest eligible constructor-season DNF rate: 47.83% (22/46).
- Red Bull 2025 has a leading-driver points share of 94.88%: Max Verstappen scored 389 of 410 team GP points.
- Points share must be read with absolute team points; zero-point seasons have undefined share.

## Limitations
DNF is not proof of mechanical failure. Constructor identities are not consolidated across rebrands. Leading-driver share measures points concentration, not skill or causation. Car performance, strategy, substitutions, reliability and race circumstances affect the metrics. Sprint points are excluded from BP2.

## Completion and remaining student actions
- [x] Different dataset from Assignment 1; source, release, licence and period documented
- [x] Collections, relationships, field definitions and data-quality checks documented
- [x] Two distinct business problems, stakeholders, metrics, denominators and thresholds documented
- [x] Three aggregation pipelines executed against Atlas; actual outputs saved
- [x] Findings, interpretations, recommendations and limitations documented
- [x] Assignment 2 merged into the repository's main branch
- [ ] Student reproduces all three pipelines in MongoDB Compass and reviews the report
- [ ] Confirm instructor access / repository visibility
- [ ] Submit repository link through LMS
