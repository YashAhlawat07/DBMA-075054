# Verification Register

**Student:** Yash Ahlawat · **075054** · PGDM (BDA), FORE School of Management  
**Last updated:** 17 December 2026

Statuses describe the evidence currently recorded in this repository. **Implemented** means an artefact exists; **Tested** means an execution or test was performed; **Verified** means the stated result has supporting evidence. Student review and course submission are tracked separately.

| # | Requirement / deliverable | Evidence | Recorded result | Status | Remaining action |
|---|---|---|---|---|---|
| R0.1 | Course requirements captured | [official_requirements.md](official_requirements.md) | Main assessment, deliverables and submission rules recorded from official course page | Verified (recorded requirements) | Read linked course resources before relying on them for project-specific design |
| A1.1 | Domain and rationale | Assignment 1 report | Synthetic Indian D2C online store selected | Implemented | — |
| A1.2 | Reproducible synthetic data | assignment1/scripts/01_generate_raw_data.py | Seeded generation; seven raw CSV datasets | Tested | — |
| A1.3 | Cleaning and validation | Assignment 1 cleaning scripts and log | 50+ checks; zero defects found in supplied generated data | Tested | — |
| A1.4 | Validator defect-detection tests | assignment1/scripts/03_test_validators.py | Injected defects detected by target checks | Verified | — |
| A1.5 | MongoDB setup, schema and load | assignment1/mongodb/01_setup_and_load.js and captured outputs | Local MongoDB load completed; recorded inserts and rejects | Tested | — |
| A1.6 | CRUD, filters, projection, sort and count | Assignment 1 query files and outputs | Commands executed; outputs captured | Tested | — |
| A1.7 | Relationship-aware queries | Assignment 1 relationship query artefacts | Recorded relationship queries returned results | Tested | — |
| A1.8 | Output reconciliation | assignment1/scripts/04_verify_outputs.py and verification output | 18/18 recorded comparisons passed | Verified | — |
| A1.9 | Data dictionary, sample documents and diagram | Assignment 1 documentation and diagram | Artefacts generated | Implemented | Review visual quality as part of report review |
| A1.10 | Assignment 1 report | assignment1/reports/assignment1_report.pdf and Markdown source | PDF generated | Implemented | Visual review and clean-machine reproduction |
| A1.11 | Assignment 1 README and viva preparation | Assignment 1 README and viva notes | Documentation present | Implemented | Student review and reproduction on a clean machine |
| A2.1 | Different dataset, source, licence and period | Assignment 2 dataset profile and report | F1DB v2026.23.0, CC BY 4.0, 2015–2026 | Verified (documented) | Student review |
| A2.2 | MongoDB structure and relationships | Dataset profile and validation report | Nine collections; 27,848 documents; reference checks recorded | Verified (Atlas evidence recorded) | Student review |
| A2.3 | Data-quality checks | ../assignment2/documentation/validation_report.md | Duplicate race-driver keys: 0; orphan references: 0; null/status reconciliation recorded | Verified (Atlas evidence recorded) | Student review |
| A2.4 | Two distinct business problems and metrics | ../assignment2/documentation/business_problems_and_metrics.md | Stakeholders, decisions, populations, fields, denominators and thresholds documented | Implemented | Student review |
| A2.5 | Three aggregation pipelines and outputs | assignment2/queries/ and assignment2/outputs/ | Three pipelines re-executed against Atlas; output documents saved | Tested / evidence recorded | Student independently reproduces in Compass |
| A2.6 | Findings, recommendations and limitations | ../assignment2/reports/assignment2_report.md | Findings and caveats documented | Implemented | Student review and ability to explain |
| A2.7 | Assignment 2 merged to main | GitHub merge commit 9b92410d5705ca5d3bfffe3e57b1b3b16ce3c84d | Feature PR merged; main contained the merged Assignment 2 work at last verification | Verified | Keep local checkout synchronised |
| P1 | Team roster and roles | ../project/README.md | Five names/roll numbers recorded; instructor approval for the five-person team confirmed by student | Verified / approved | Retain approved roster and confirm contribution ownership |
| P2 | Team dataset selection | Project planning notes | Airline Passenger Satisfaction shortlisted for evaluation | In progress | Confirm source/terms and complete the full data-quality assessment |
| P3 | Team MongoDB model, queries and reconciliation | No completed execution evidence recorded | Not yet evidenced | Not started | Begin only after dataset validation and question mapping |
| P4 | Team dashboard and presentation | No completed dashboard/deck evidence recorded | Not yet evidenced | Not started | Build after validated data and query outputs exist |
| S1 | Instructor access and LMS submission | Submission checklist and blocker register | Access and LMS submission not confirmed | Blocked / pending | Confirm permitted repository access and submit link through LMS |

## Verification boundaries

- A checked-in file is not automatically proof that a query was executed.
- Assignment 2 execution and Atlas quality figures are recorded in its validation report; the student must still reproduce and understand the work.
- The team-project dataset is a candidate only. No validation, MongoDB import, dashboard or presentation completion is claimed. The five-person team-size approval is resolved.
- Deadlines and LMS submission are not inferred from repository activity.
