# Assignment 2 — MongoDB Validation Report

**Executed:** 16 December 2026  
**Database:** `F1_analytics_2015-2026`  
**Source:** F1DB release `v2026.23.0`, CC BY 4.0  
**Method:** Read-only MongoDB Atlas counts, finds and aggregation pipelines. No database documents or indexes were changed.

## 1. Collection counts

| Collection | Expected / observed documents | Result |
|---|---:|---|
| drivers | 59 | Pass |
| constructors | 23 | Pass |
| circuits | 33 | Pass |
| races | 256 | Pass |
| race_results | 5,207 | Pass |
| qualifying_results | 5,190 | Pass |
| pit_stops | 9,117 | Pass |
| driver_standings | 5,364 | Pass |
| constructor_standings | 2,599 | Pass |
| **Total** | **27,848** | **Pass** |

The race collection covers 2015–2026 inclusive and contains 33 distinct circuit IDs.

## 2. Race-result quality checks

| Check | Observed result |
|---|---:|
| race_results documents | 5,207 |
| Null year | 0 |
| Null constructorId | 0 |
| Null driverId | 0 |
| Null raceId | 0 |
| Null points | 2,647 |
| Null positionNumber | 778 |
| Duplicate (raceId, driverId) keys | 0 |
| Orphan race references | 0 |
| Orphan driver references | 0 |
| Orphan constructor references | 0 |

The 778 null finishing-position values reconcile exactly to the status categories DNF (714), DNS (43), DSQ (17), DNP (2) and NC (2). These statuses are kept distinct. Null points are converted to zero only when summing points; null finishing positions are not converted to zero.

## 3. Race-result population reconciliation

| Metric | Verified value |
|---|---:|
| Entries | 5,207 |
| Actual starts (entries excluding DNS and DNP) | 5,162 |
| DNF | 714 |
| DNS | 43 |
| DNP | 2 |
| DSQ | 17 |
| NC | 2 |
| Grand Prix points total (null points treated as zero) | 25,918.5 |

## 4. Assignment 2 pipeline execution

### BP1 — Constructor Reliability Risk

- Overall constructor pipeline: **14** constructors meet the 100-start minimum.
- Constructor-season pipeline: **122** constructor-season records meet the 20-start minimum.
- Highest overall DNF rate in the eligible set: **Toro Rosso, 23.04%** (47 DNF / 204 starts).
- Lowest overall DNF rate in the eligible set: **Mercedes, 6.05%** (31 / 512).
- Highest seasonal example: **Lotus, 2015, 39.47%** (15 / 38).

DNF is an observed race status; it does not identify mechanical cause or assign responsibility.

### BP2 — Dependence on the Leading Driver

The initial uploaded pipeline counted driver groups with zero actual starts. That could incorrectly inflate the participating-driver count and include a non-participating driver in the points-gap calculation.

**Correction:** after grouping by season, constructor and driver, the pipeline now filters to `driverStarts > 0` before sorting and grouping by constructor-season. The second-stage `driverCount` therefore counts only drivers with at least one actual start.

- Corrected pipeline execution: **122** qualifying constructor-season records.
- Minimums: at least 30 team starts and at least two participating drivers.
- 2015 McLaren now has two participating drivers; its leading-driver share is **59.26%** and points gap is **5** (16 points versus 11).
- Constructor substitutions remain represented as additional participating drivers when they actually started.

The metric measures concentration of Grand Prix points, not driver skill or causation. Sprint points are excluded.

## 5. Circuit dashboard cross-check

The companion F1 project's saved BP5 circuit-type output was compared with a fresh aggregation on the current Atlas database. Both report:

| Circuit type | Races | Unique circuits | Average course length | Average turns |
|---|---:|---:|---:|---:|
| RACE | 183 | 23 | 5.197 km | 15.75 |
| STREET | 66 | 9 | 5.023 km | 18.68 |
| ROAD | 7 | 1 | 5.848 km | 18.00 |
| **Total** | **256** | **33** | — | — |

The `circuits` reference collection separately contains 33 records, with mean length **5.213 km** and mean turns **16.58**. The screenshot's 21-circuit figure does not describe the complete 2015–2026 race collection as currently loaded. The public MongoDB Charts pages could not be inspected by the web reader, so their saved filters or historical snapshot cannot be confirmed. Do not use the 21-circuit figure as a full-period database total without checking the chart filter.

## 6. Output files

The executed outputs are stored in `../outputs/`:

- `BP1_Q1_constructor_reliability.json`
- `BP1_Q2_constructor_reliability_by_season.json`
- `BP2_Q1_leading_driver_points_share.json`

The corrected BP2 pipeline is stored in `../queries/BP2_Q1_leading_driver_points_share.json`.

## 7. Remaining assignment work

- Interpret the complete outputs in the student's own words.
- Add recommendations tied to the findings and explain practical limitations.
- Prepare the final report/submission evidence and submit the repository link.

This report records query execution and data checks; it is not a substitute for the student's interpretation or final report.
