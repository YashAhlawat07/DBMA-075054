# Official Requirements — BDMA (FORE School of Management)

**Source:** https://adityadua.com/BDMA/assignments.html ("Assignments & Assessment | BDMA")
**Date checked:** 2026-12-06 (page read in full through the browser; HTTP 200).
Linked pages (Lecture 14 practice, reference dashboard, Atlas Charts guide, Commands) were listed but **not yet read** — see "Unresolved".

Sections 1–2 are **official** (quoted/paraphrased from the page). Section 3 is **my implementation recommendation** and is not official.

## 1. Official requirements

### Grading
| Component | Format | Marks |
|---|---|---:|
| Assignment 1 — MongoDB Basics & Data Preparation | Individual | 15 |
| Assignment 2 — Two Business Problems | Individual | 15 |
| Project — Validated Data, Dashboard & Presentation | Team of 3–4 | 20 |
| Total | | 50 |

Project rubric is /100, scaled: contribution = score ÷ 100 × 20. Deadlines: **TBC** on LMS / in class; do not infer from lecture numbers. Project presentations are in Lectures 19–20 (12 min + 5 min Q&A); schedule announced separately.

### Assignment 1 (15, individual)
- Create own dataset for a real-world domain; state what one document represents and how it was created; label synthetic data and document generation rules.
- Explain relationships: entities, identifiers, links; sample documents; relationship diagram or table; what is embedded vs referenced and why.
- Data dictionary: meaning, type, units, allowed values, whether missing is valid.
- Clean & validate: duplicates, missing values, inconsistent types, dates, spelling/category variants, invalid ranges, broken references; record findings, fix, before/after counts.
- Demonstrate MongoDB basics: runnable creation/insertion and query commands — filters, projections, sorting, counts; relationship-aware queries; explain output.
- Submit: dataset or reproducible generation script, sample documents, data dictionary, relationship explanation, cleaning/validation log, MongoDB commands and outputs.

### Assignment 2 (15, individual)
- A different dataset from Assignment 1; two distinct business problems using queries and aggregation pipelines.
- Document source, permission/licence, period, record meaning, field definitions, relationships; apply quality checklist; retain cleaning evidence.
- Per problem: stakeholder, decision, population, period, metric, required fields.
- Explain stage order, units, numerator/denominator; justify thresholds when ranking rates.
- Runnable queries + outputs; reconcile counts/totals to cleaned source.
- Interpret: finding, business meaning, supported recommendation, limitations; separate observation / assumption / causal claim.
- Submit: source + preparation steps, two problem statements, runnable queries, results, inferences, limitations. No separate dashboard.

### Dataset Quality Checklist (all three deliverables)
Source & scope · Meaning & types (dictionary, units/currency, null meaning) · Uniqueness & relationships (meaningful-key duplicates, valid IDs, orphan references, embedded-to-parent relation) · Validity & plausibility (non-negative qty, sensible dates, allowed statuses, compatible totals; investigate outliers, don't delete merely for size) · Cleaning trail (raw + cleaned, reproducible transforms, counts, reasons) · Fitness for the question. **If a check finds nothing, record that; don't invent errors.**

### Team Project (20)
- 3–4 students. ≥4 problem statements for a team of 3 (one per student + ≥1 shared); ≥5 for a team of 4. Shared statement must integrate into a group-level decision, not repeat one member's question. Different chart types ≠ different problems.
- Per statement: ID, owner (or "whole group"), stakeholder, decision, metric, population, period; mapped to required fields, validation checks, queries, dashboard charts, final inference.
- Dataset chosen from the questions (public sources e.g. Kaggle, data.gov.in, RBI, NSE; record source/terms). Workplace data only with permission and sanitised. Justify join keys; check unmatched/duplicate matches.
- Reproducible analysis with reconciliation checks.
- Dashboard: Atlas Charts, or the Lecture 18 Redis dashboard pattern where appropriate; map charts to statements; disclose units, filters, populations, rate denominators.
- Inferences + recommendations; what data cannot establish. Final slide must contain an action verb.
- Presentation: slide deck, dashboard access, artefacts, setup instructions, individual contributions; every student explains their own statement and the shared conclusion.

### Project rubric (/100)
Dataset 20 · Problem statements 20 · Dashboard 20 · Inference 20 · Questions during presentation 10 · Overall working 10 (includes fallback for live demo).

### Submission rules
- Submit repository links through the **LMS**; individual work per assignment; one shared project submission per team.
- Individual repo e.g. `bdma-<roll-number>` with `assignment1/` and `assignment2/`; team repo with `project/` listing every member and owned problems.
- Reproducible artefacts (not just screenshots): runnable scripts, results, dataset docs, model explanation, cleaning evidence; shareable data or generation instructions; no restricted data. Project: deck, dashboard link, screenshots/recording fallback.
- `README.md` in each submission folder: problems, source/preparation, setup/import commands, query order, expected results, limitations. Project README maps problem ID + owner → query, chart, inference.
- **Never commit a connection string** — use `.env` + `.gitignore`. A leaked Atlas URI in a public repo is an automatic deduction.
- Repository must be **public or lecturer added as collaborator**; otherwise treated as unsubmitted.

### Policies
- Late: 10% of component per started day, max 3 days, then unmarked; Git commit timestamps are the record.
- Discussing approach: encouraged. Sharing queries/memo text on individual work: not permitted.
- AI: permitted and expected; **disclose in README (one line on what it was used for)**; student fully answerable. Unexplainable output = not submitted.
- Confidential workplace data: only with written permission and de-identified.

### How submissions lose marks (official list)
Dashboard without recommendation · unchecked data / unclear ownership · ranking a rate without a volume floor (example: 43.48% on 46 bookings) · unlabelled axes/undisclosed filters · correlation as causation · `$avg` over missing fields · live demo without fallback · copying the course (Uber) schema.

## 2. Unresolved / not on the page
- Deadlines and LMS link (TBC).
- Lecturer's GitHub username / preferred access method (public vs collaborator).
- Whether roll-number-named repo (`bdma-<roll>`) is mandatory; current repo is `DBMS-Individual-Assignment-1`.
- Team membership and roll numbers.
- Linked pages not yet read: lecture14/practice.html, dashboard/index.html, atlas-charts.html, commands.html.

## 3. My implementation recommendations (not official)
- Synthetic, reproducible Assignment 1 dataset generated by seeded Python script; labelled synthetic everywhere.
- Use `$lookup` only on genuine references; embed line items inside orders.
- Always show volume alongside any rate; apply a minimum-count floor.
- Capture all outputs by actually running `mongosh`/`pymongo` against a real MongoDB.
