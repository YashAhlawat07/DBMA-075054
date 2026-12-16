# Dataset Profile and Quality Evidence

## Source and scope
- F1DB Formula 1 Database, release `v2026.23.0`.
- Source: https://github.com/f1db/f1db
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0).
- Analytical period: 2015–2026 inclusive.
- Processed subset: companion repository `YashAhlawat07/FORE-BDMA-F1-Performance-Analytics`, `data/processed/2015-2026/`.
- MongoDB Atlas database checked: `F1_analytics_2015-2026`.

## Collections and live counts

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

Counts were read from the live Atlas collections on 16 December 2026.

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

## Executed quality checks

| Check | Result |
|---|---:|
| race_results count | 5,207 |
| Null year / constructorId / driverId / raceId | 0 / 0 / 0 / 0 |
| Null points | 2,647 |
| Null positionNumber | 778 |
| Duplicate (raceId, driverId) keys | 0 |
| Orphan race references | 0 |
| Orphan driver references | 0 |
| Orphan constructor references | 0 |

The 778 null `positionNumber` values reconcile to DNF 714, DNS 43, DSQ 17, DNP 2 and NC 2. These statuses remain distinct. The race-result population contains 5,207 entries and 5,162 actual starts after excluding DNS and DNP. The sum of Grand Prix points is 25,918.5 when null points are treated as zero for summation.

Detailed methodology and output evidence are in [the validation report](validation_report.md). The companion repository also contains source/licence notes, data dictionary, data-quality audit, import verification and relationship validation.

## Cleaning and analytical treatment
- Preserve raw and processed files; do not silently remove unusual observations.
- DNS and DNP are excluded from actual-start denominators.
- DNF, DSQ and NC remain distinct outcomes.
- Null points are treated as zero only in point summations.
- Null finishing positions are not converted to zero.
- Constructor IDs remain distinct across historical rebrands unless a documented mapping is justified.
- A DNF does not establish mechanical cause or team responsibility.
