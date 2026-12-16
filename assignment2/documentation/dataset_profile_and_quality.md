# Dataset Profile and Quality Evidence

## Source and scope
- F1DB Formula 1 Database, release `v2026.23.0`.
- Source: https://github.com/f1db/f1db
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0).
- Analytical period: 2015–2026 inclusive.
- Processed subset: companion repository `YashAhlawat07/FORE-BDMA-F1-Performance-Analytics`, `data/processed/2015-2026/`.

## Collections and counts
| Collection | Documents | Record meaning |
|---|---:|---|
| drivers | 59 | Driver reference |
| constructors | 23 | Constructor reference |
| circuits | 33 | Circuit reference |
| races | 256 | Grand Prix event |
| race_results | 5,207 | Driver's entry/result in a Grand Prix |
| qualifying_results | 5,190 | Driver qualifying result |
| pit_stops | 9,117 | Recorded pit stop |
| driver_standings | 5,364 | Driver championship snapshot |
| constructor_standings | 2,599 | Constructor championship snapshot |
| **Total** | **27,848** | |

## Fields used
| Field | Meaning | Type/unit | Null treatment |
|---|---|---|---|
| raceId | Grand Prix identifier | integer ID | Required relationship key |
| year | Season year | integer | Required |
| constructorId | Constructor key | string ID | Required |
| driverId | Driver key | string ID | Required |
| positionText | Finish/status | categorical string | Preserve distinct statuses |
| positionNumber | Classified finish position | integer/null | Never convert null to zero |
| points | Grand Prix points | numeric/null | Null to zero only in sum |

## Checks to execute and record
1. Confirm `race_results` count = 5,207.
2. Check null `constructorId`, `driverId`, `year` in included records.
3. Check duplicate `(raceId, driverId)` keys.
4. Check every used `constructorId` matches `constructors.id`.
5. Reconcile BP1 total starts to race-result population after excluding DNS/DNP.
6. Reconcile BP2 grouped driver points/starts to constructor-season totals.
7. Preserve raw/processed files and record cleaning trail; do not remove unusual observations without documented reason.

The companion repository contains detailed source/licence notes, data dictionary, data-quality audit, import verification and relationship validation. Its status audit documents null `positionNumber` values across DNF, DNS, DSQ, DNP and NC. These statuses must not be merged. Assignment 2 output reconciliation is pending actual MongoDB execution.
