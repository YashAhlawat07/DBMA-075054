# Verification Register

Statuses: Not started · In progress · Implemented · Tested · Verified · Blocked. "Verified" only with evidence.

Last updated: 2026-12-07. Original execution evidence is from 2026-12-06 on Windows, MongoDB 8.0.4 portable, mongosh 2.3.8 and Python 3.12.10.

| # | Requirement | Evidence / implementation | Actual result | Status | Remaining issue |
|---|---|---|---|---|---|
| R0.1 | Official requirements recorded | documentation/official_requirements.md | Requirements recorded from course page | Verified | Linked course pages not yet reviewed |
| A1.1 | Domain and rationale | assignment1/reports/assignment1_report.md | Synthetic Indian D2C online store selected | Implemented | — |
| A1.2 | Dataset or reproducible generation method | Seven raw CSV files; original seeded generator retained | 200 customers, 252 addresses, 60 products, 120 specs, 600 orders, 1,143 order lines, 279 reviews | Tested | Original generation workflow uses Python |
| A1.3 | Cleaning and validation evidence | assignment1/documentation/cleaning_log.md | 57 checks; 0 defects before and after | Tested | Original checks executed by Python; Compass does not reproduce all cross-file checks |
| A1.4 | Validator can detect test defects | Original validator self-test output | 13 injected defects; 15 target checks fired | Verified | Python-based test; retained as historical evidence |
| A1.5 | Database, collections, validation and loading | Original MongoDB setup script and captured output | 200/60/600/279 inserted; 0 rejected | Tested | Original execution uses mongosh; Compass import path still needs user-side verification |
| A1.6 | CRUD, filters, projection, sorting and counts | Original query outputs; new Compass workflow guide | Original demonstrations captured | Tested | Capture and document equivalent Compass operations |
| A1.7 | Relationship-aware queries | Original relationship-query output | L1–L6 returned results | Tested | Demonstrate equivalent $lookup in Compass Aggregations tab |
| A1.8 | Results reconciled to source | Original verification_report.txt | 18/18 comparisons passed | Verified | Independent comparison used Python; retain report and explain provenance |
| A1.9 | Data dictionary, sample docs, relationship model | assignment1/documentation and diagram | Dictionary has 46 field entries | Implemented | Visual review of final report pending |
| A1.10 | Final report | assignment1/reports/assignment1_report.pdf | PDF generated | Implemented | Page-by-page visual review pending |
| A1.11 | Compass workflow | assignment1/documentation/compass_workflow.md | Written and committed on mongodb-only-csv | Implemented | Must be tested in user's local Compass |
| A1.12 | Runnable creation/insertion/query commands | Official requirement; original scripts retained | Original scripts and outputs exist | In progress | Determine whether lecturer accepts Compass GUI artefacts or requires command files |
| A1.13 | Clean reproduction | No clean-machine run recorded | Not yet demonstrated | Not started | Perform from a clean setup |
| S1 | Repository access and LMS submission | submission checklist / blocker register | Repository currently private | Blocked | Public release or lecturer collaborator access after secrets audit |
