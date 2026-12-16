# Database Management Systems — Individual Assignments

**Student:** Yash Ahlawat  
**Roll number:** 075054  
**Institution:** FORE School of Management  
**Programme:** PGDM (BDA)

This repository contains **only the two individual DBMS assignments**: their requirements, datasets, data preparation, MongoDB implementation, queries, outputs, reports and submission evidence. It does not contain the separate team project.

**Official course requirements:** [Assignments & Assessment — BDMA](https://adityadua.com/BDMA/assignments.html). The course requirement record is in [documentation/official_requirements.md](documentation/official_requirements.md).

## Assignment 1 — MongoDB Basics & Data Preparation (15 marks)

[Open Assignment 1 folder](assignment1/README.md)

Uses an explicitly synthetic direct-to-consumer online-store dataset. The assignment demonstrates document modelling, embedded and referenced relationships, a data dictionary, cleaning and validation, MongoDB CRUD and query operations, relationship-aware queries, captured outputs and a written report.

**Dataset:** generated reproducibly for this assignment. Raw CSV files, cleaned NDJSON files, generation/preparation scripts and supporting documentation are under `assignment1/`.

**Evidence:** data dictionary, sample documents, relationship diagram, cleaning log, validation tests, MongoDB setup/load and query artefacts, captured outputs, reconciliation checks, report and viva preparation.

## Assignment 2 — Two Business Problems (15 marks)

[Open Assignment 2 folder](assignment2/README.md) · [Read the analysis report](assignment2/reports/assignment2_report.md)

Uses the F1DB Formula 1 Database, release `v2026.23.0`, licensed under CC BY 4.0, with the 2015–2026 subset. The MongoDB Atlas database is **F1_analytics_2015-2026**, containing nine collections and 27,848 documents.

| Business problem | Management question | Main method |
|---|---|---|
| BP1 — Constructor Reliability Risk | Which constructors and constructor-seasons warrant further race-completion investigation? | DNF rates using actual-start denominators and minimum-volume thresholds |
| BP2 — Dependence on the Leading Driver | How concentrated is a constructor's season Grand Prix points contribution in its leading participating driver? | Driver points share with participation and team-start thresholds |

**Selected descriptive findings:**
- Highest eligible overall DNF rate: Toro Rosso, 23.04% (47/204).
- Lowest eligible overall DNF rate: Mercedes, 6.05% (31/512).
- Highest eligible constructor-season DNF rate: Aston Martin, 2026, 47.83% (22/46).
- Red Bull, 2025: Max Verstappen scored 389 of 410 team Grand Prix points (94.88%).

Three aggregation pipelines were executed against Atlas. Query files, returned output documents, dataset profiling, validation evidence, business-problem definitions and the report are stored under `assignment2/`.

## Repository structure

| Path | Contents |
|---|---|
| `assignment1/` | Assignment 1 dataset, scripts, data model, queries, outputs and report |
| `assignment2/` | Assignment 2 dataset profile, quality evidence, business problems, queries, outputs and report |
| `documentation/` | Official requirements and shared verification, blocker, plan and submission records |

## Tools and working approach

- **Database:** MongoDB Community Server / MongoDB Atlas, MongoDB Compass and mongosh.
- **Data preparation:** reproducible scripts and CSV/NDJSON artefacts where used by the relevant assignment.
- **Version control:** Git and GitHub.
- **Reproducibility:** each assignment records its dataset source or generation method, data definitions, preparation, queries, outputs, quality checks and limitations.

Assignment 1 uses a local MongoDB database. Assignment 2 uses the Atlas database named above. Never commit Atlas connection strings, passwords, API keys or other credentials; keep secrets outside version control and follow `.gitignore`.

## Academic integrity and AI-use disclosure

AI tools were used in parts of the coursework to support research planning, query development, debugging, documentation and report drafting. Specific use is disclosed in the relevant assignment documentation. The student remains responsible for validating data and outputs, understanding the implementation, and being able to explain and defend the submitted work.

## Final submission checks

- [ ] Complete Assignment 1's outstanding visual PDF review and clean-machine reproduction.
- [ ] Reproduce the three Assignment 2 pipelines in MongoDB Compass and review the report.
- [ ] Confirm instructor access / repository visibility as permitted.
- [ ] Complete a final secrets and artefact audit.
- [ ] Confirm deadlines and submit the required repository link through the LMS.

A GitHub commit or merge does not, by itself, constitute LMS submission.

---

**Maintained by:** Yash Ahlawat · 075054 · PGDM (BDA) · FORE School of Management
