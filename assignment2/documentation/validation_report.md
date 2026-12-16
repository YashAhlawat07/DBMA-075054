# Assignment 2 — MongoDB Validation Report

**Executed:** 2026-12-17  
**Database:** `F1_analytics_2015-2026`  
**Source:** F1DB release `v2026.23.0`, CC BY 4.0  
**Method:** Read-only MongoDB Atlas counts and aggregation pipelines. No database documents or indexes were changed.

## Collection counts
| Collection | Documents |
|---|---:|
| drivers | 59 |
| constructors | 23 |
| circuits | 33 |
| races | 256 |
| race_results | 5,207 |
| qualifying_results | 5,190 |
| pit_stops | 9,117 |
| driver_standings | 5,364 |
| constructor_standings | 2,599 |
| **Total** | **27,848** |

The race collection covers 2015–2026 inclusive and contains 33 distinct circuit IDs.

## Race-result quality checks
| Check | Observed result |
|---|---:|
| Documents | 5,207 |
| Null year / constructorId / driverId / raceId | 0 / 0 / 0 / 0 |
| Null points | 2,647 |
| Null positionNumber | 778 |
| Duplicate (raceId, driverId) keys | 0 |
| Orphan race references | 0 |
| Orphan driver references | 0 |
| Orphan constructor references | 0 |

The 778 null finishing-position values reconcile to DNF 714, DNS 43, DSQ 17, DNP 2 and NC 2. These statuses remain distinct. Null points are converted to zero only when summing points; null finishing positions are not converted to zero.

## Race-result population reconciliation
| Metric | Verified value |
|---|---:|
| Entries | 5,207 |
| Actual starts (excluding DNS and DNP) | 5,162 |
| DNF | 714 |
| DNS | 43 |
| DNP | 2 |
| DSQ | 17 |
| NC | 2 |
| Grand Prix points total (null points treated as zero) | 25,918.5 |

## Assignment 2 pipeline execution
All three pipelines were re-executed against Atlas on 2026-12-17. Full outputs are stored in `../outputs/`.

### BP1 — Constructor Reliability Risk
- Overall: **14** constructors meet the 100-start minimum.
- Seasonal: **122** constructor-season records meet the 20-start minimum.
- Highest overall eligible DNF rate: **Toro Rosso, 23.04%** (47 / 204).
- Lowest overall eligible DNF rate: **Mercedes, 6.05%** (31 / 512).

Highest seasonal DNF rates meeting the 20-start minimum:
| Constructor-season | Starts | DNF | DNF rate |
|---|---:|---:|---:|
| Aston Martin — 2026 | 46 | 22 | 47.83% |
| Lotus — 2015 | 38 | 15 | 39.47% |
| Cadillac — 2026 | 45 | 16 | 35.56% |
| McLaren — 2017 | 38 | 13 | 34.21% |
| McLaren — 2015 | 36 | 12 | 33.33% |

DNF is an observed status, not proof of mechanical failure or team responsibility.

### BP2 — Dependence on the Leading Driver
The final pipeline filters `driverStarts > 0` before counting participating drivers, then sorts by driver points descending with driver ID ascending as a deterministic tie-breaker.
- Corrected output: **122** qualifying constructor-season records.
- Minimums: 30 team starts and two participating drivers.
- 2015 McLaren: Jenson Button 16 points; Fernando Alonso 11; team total 27; share **59.26%**; gap **5**.
- Red Bull 2025: Max Verstappen 389 of 410 team GP points; share **94.88%**.

The metric measures GP points concentration, not driver skill or causation. Sprint points are excluded. Zero-team-points seasons have an undefined share and return null.

## Circuit dashboard cross-check
| Circuit type | Races | Unique circuits | Average course length | Average turns |
|---|---:|---:|---:|---:|
| RACE | 183 | 23 | 5.197 km | 15.75 |
| STREET | 66 | 9 | 5.023 km | 18.68 |
| ROAD | 7 | 1 | 5.848 km | 18.00 |
| **Total** | **256** | **33** | — | — |

The `circuits` reference collection contains 33 records, mean length 5.213 km and mean turns 16.58. The earlier screenshot's 21-circuit figure does not describe the full 2015–2026 race population currently in Atlas. The public Charts page's saved filters could not be inspected, so the exact reason remains unconfirmed.

## Reproducibility artefacts
- `../queries/BP1_Q1_constructor_reliability.json`
- `../queries/BP1_Q2_constructor_reliability_by_season.json`
- `../queries/BP2_Q1_leading_driver_points_share.json`
- Three matching JSON output files in `../outputs/`

Run the pipelines in MongoDB Compass against `race_results` in `F1_analytics_2015-2026`. BP1 and BP2 use `$lookup` to obtain constructor names.

## Remaining submission actions
- Student personally reproduces the three pipelines in MongoDB Compass and reviews the outputs.
- Student prepares to explain denominators, status handling, thresholds and limitations.
- Confirm instructor repository access and submit the repository link through the required course process.

This report records database checks and query execution; the student remains responsible for understanding and presenting the work.
