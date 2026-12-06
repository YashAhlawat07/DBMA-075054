# Overall Project Plan

| Phase | Scope | Status |
|---|---|---|
| 1 | Requirements, environment, structure, registers, README | Done (see verification_register.md) |
| 2 | Assignment 1: synthetic D2C store, MongoDB model, cleaning, queries, report, viva | Implemented & tested locally; report visual review + roll number pending |
| 3 | Assignment 2: different public dataset, two business problems, aggregation analysis, report | Not started |
| 4 | Team project: ≥4 problem statements (3 members), dataset, MongoDB, Atlas Charts dashboard, deck, Q&A | Not started — needs team details and Atlas access |
| 5 | Final audit, re-run all scripts, secrets check, public/collaborator access, LMS submission | Not started |

## Environment
Portable MongoDB 8.0.4 + mongosh 2.3.8 in git-ignored `tools/`; local data in git-ignored `.mongo-data/`; Python 3.12 with pymongo, matplotlib, reportlab installed for the user. No credentials are used.

## Principles
Official page is the authority (`official_requirements.md`). Every number in a report comes from an executed script. Zero-defect checks are reported as zero. Three deliverables stay separate (`assignment1/`, `assignment2/`, `project/`).
