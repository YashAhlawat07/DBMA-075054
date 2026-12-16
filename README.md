# Database Management Systems — Coursework Portfolio

**Student:** Yash Ahlawat  
**Roll number:** 075054  
**Institution:** FORE School of Management  
**Programme:** PGDM (BDA)

This repository contains the individual DBMS coursework and the working area for the team project. It keeps source notes, data preparation evidence, MongoDB queries, executed outputs, reports and submission checks alongside each deliverable.

> **Submission note:** GitHub is the version-controlled evidence repository. The course requirements specify that repository links are submitted through the LMS. A GitHub commit or merge does not, by itself, constitute LMS submission.

## Coursework status

| Deliverable | Weight | Current status | Work and evidence |
|---|---:|---|---|
| Assignment 1 — MongoDB Basics & Data Preparation | 15 marks | Implemented and tested locally; final review pending | Synthetic D2C store dataset, data model, cleaning and validation, MongoDB commands, captured outputs and report. |
| Assignment 2 — Two Business Problems | 15 marks | Analysis and documentation completed; student review and submission pending | F1DB dataset (2015–2026), Atlas validation, three aggregation pipelines, saved outputs, findings and report. Merged into main. |
| Team Project — Validated Data, Dashboard & Presentation | 20 marks | Planning and dataset evaluation | Team details recorded; Airline Passenger Satisfaction is a candidate under evaluation. Validation, MongoDB implementation, dashboard and presentation are not yet evidenced as complete. |

**Official course requirements:** [Assignments & Assessment — BDMA](https://adityadua.com/BDMA/assignments.html). The repository's working record is in [official_requirements.md](documentation/official_requirements.md). Deadlines and LMS submission links must be confirmed through the LMS or instructor; none are assumed here.

## Assignment 1 — MongoDB Basics & Data Preparation

[Open Assignment 1 folder](assignment1/README.md)

A reproducible, explicitly synthetic direct-to-consumer online-store dataset demonstrates document modelling, embedded versus referenced relationships, data cleaning, validation, MongoDB CRUD and query operations, and relationship-aware queries.

**Evidence includes:** raw and cleaned datasets; generation and preparation scripts; data dictionary; sample documents and relationship documentation; cleaning and validation log; validator tests and reconciliation checks; MongoDB setup/load and query artefacts with captured outputs; written report and viva preparation.

**Remaining student checks:** visual review of the report PDF and reproduction on a clean machine. See the [submission checklist](documentation/submission_checklist.md) and [verification register](documentation/verification_register.md).

## Assignment 2 — Two Business Problems

[Open Assignment 2 folder](assignment2/README.md) · [Read the analysis report](assignment2/reports/assignment2_report.md)

This assignment analyses the F1DB Formula 1 Database, release v2026.23.0, under CC BY 4.0, using the 2015–2026 subset. The Atlas database **F1_analytics_2015-2026** contains nine collections and 27,848 documents.

| Business problem | Management question | Main method |
|---|---|---|
| BP1 — Constructor Reliability Risk | Which constructors and constructor-seasons warrant further race-completion investigation? | DNF rates with actual-start denominators and minimum-volume thresholds. |
| BP2 — Dependence on the Leading Driver | How concentrated is a constructor's season Grand Prix points contribution in its leading participating driver? | Driver points share, with participation and team-start thresholds. |

**Selected findings (descriptive, not causal):**
- Highest eligible overall DNF rate: Toro Rosso, 23.04% (47/204).
- Lowest eligible overall DNF rate: Mercedes, 6.05% (31/512).
- Highest eligible constructor-season DNF rate: Aston Martin, 2026, 47.83% (22/46).
- Red Bull, 2025: Max Verstappen scored 389 of 410 team Grand Prix points (94.88%).

Three aggregation pipelines were executed against MongoDB Atlas; returned documents are saved under [assignment2/outputs](assignment2/outputs/). Query files and Compass import instructions are in [assignment2/README.md](assignment2/README.md). The report and validation report record methods, checks, interpretations and limitations.

**Remaining student checks:** reproduce the three pipelines in MongoDB Compass, review and be prepared to explain the report, confirm instructor access, and submit the repository link through the LMS.

## Team Project — Validated Data, Dashboard & Presentation

[Open Team Project folder](project/README.md)

The team project is in its planning and dataset-evaluation stage. Airline Passenger Satisfaction has been shortlisted for evaluation, not yet recorded as a validated final dataset. Source, licence, data dictionary, null semantics, uniqueness, relationships, plausibility, cleaning trail and fitness must be checked before analysis is treated as ready.

The currently recorded team list contains five students. The official course brief specifies a team of **3–4**; instructor approval or a team-size correction is required before treating the roster as final. No dashboard, query execution or presentation completion is claimed.

## Repository guide

| Path | Contents |
|---|---|
| [assignment1/](assignment1/README.md) | Individual Assignment 1 artefacts, scripts, data, queries, outputs and report |
| [assignment2/](assignment2/README.md) | Individual Assignment 2 overview, query instructions, outputs and report |
| [project/](project/README.md) | Team project planning and evidence as it is developed |
| [documentation/official_requirements.md](documentation/official_requirements.md) | Course requirements and unresolved items |
| [documentation/overall_project_plan.md](documentation/overall_project_plan.md) | Phases and current progress |
| [documentation/verification_register.md](documentation/verification_register.md) | Requirement-to-evidence verification register |
| [documentation/blocker_register.md](documentation/blocker_register.md) | Open dependencies and blockers |
| [documentation/submission_checklist.md](documentation/submission_checklist.md) | Student review, access and LMS submission checklist |

## Tools and working approach

- **Database:** MongoDB Community Server / MongoDB Atlas, MongoDB Compass and mongosh.
- **Data preparation and reporting:** Python where used by Assignment 1; CSV/NDJSON and documented source artefacts.
- **Version control:** Git and GitHub.
- **Dashboard:** MongoDB Atlas Charts is planned for the team project; no dashboard is represented as complete.
- **Reproducibility:** each assignment documents its source, data model, queries, outputs, quality checks and limitations.

Assignment 1 uses a local MongoDB database. Assignment 2 uses the Atlas database named above. Never commit Atlas connection strings, passwords, API keys or other credentials; keep secrets outside version control and follow the repository's .gitignore.

## Academic integrity and AI-use disclosure

AI tools were used in parts of the coursework to support research planning, query development, debugging, documentation and report drafting. Specific use is disclosed in the relevant assignment README/report. The student remains responsible for validating data and outputs, understanding the implementation, and being able to explain and defend the submitted work.

## Final submission checks

- [ ] Complete the remaining Assignment 1 visual and clean-machine review.
- [ ] Reproduce the Assignment 2 pipelines in Compass and review the report.
- [ ] Confirm the final team size and obtain instructor approval if a five-person team is proposed.
- [ ] Complete team dataset validation before treating it as final.
- [ ] Confirm that the instructor can access the repository (public or collaborator access, as permitted).
- [ ] Complete a final secrets and artefact audit.
- [ ] Submit the required repository link(s) through the LMS.

See [documentation/submission_checklist.md](documentation/submission_checklist.md) for the detailed status.

---

**Maintained by:** Yash Ahlawat · 075054 · PGDM (BDA) · FORE School of Management
