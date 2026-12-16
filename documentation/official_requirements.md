# Official Requirements — Individual DBMS Assignments

**Source:** https://adityadua.com/BDMA/assignments.html (Assignments & Assessment | BDMA)  
**Date checked:** 2026-12-06.

This document records only the requirements relevant to the two individual DBMS assignments in this repository. Team-project requirements are intentionally excluded.

## 1. Assessment

| Component | Format | Marks |
|---|---|---:|
| Assignment 1 — MongoDB Basics & Data Preparation | Individual | 15 |
| Assignment 2 — Two Business Problems | Individual | 15 |

Deadlines and LMS submission links must be confirmed through the LMS or instructor; they are not inferred here.

## 2. Assignment 1 — MongoDB Basics & Data Preparation

- Create a dataset for a real-world domain; state what one document represents and how it was created. Label synthetic data and document generation rules.
- Explain entities, identifiers and relationships; provide sample documents and a relationship diagram or table; explain what is embedded versus referenced and why.
- Provide a data dictionary with field meaning, type, units, allowed values and whether missing values are valid.
- Clean and validate duplicates, missing values, inconsistent types, dates, spelling/category variants, invalid ranges and broken references. Record findings, fixes and before/after counts.
- Demonstrate MongoDB basics with runnable creation/insertion and query commands: filters, projections, sorting, counts and relationship-aware queries. Explain outputs.
- Submit the dataset or reproducible generation script, sample documents, data dictionary, relationship explanation, cleaning/validation log, MongoDB commands and outputs.

## 3. Assignment 2 — Two Business Problems

- Use a different dataset from Assignment 1 and define two distinct business problems using queries and aggregation pipelines.
- Document source, permission/licence, period, record meaning, field definitions and relationships; apply the data-quality checklist and retain cleaning evidence.
- For each problem, define the stakeholder, decision, population, period, metric and required fields.
- Explain aggregation stage order, units, numerator/denominator and justify thresholds when ranking rates.
- Provide runnable queries and outputs; reconcile counts/totals to the prepared source.
- Interpret findings, business meaning, supported recommendations and limitations. Separate observations, assumptions and causal claims.
- Submit source and preparation steps, two problem statements, runnable queries, results, inferences and limitations. A separate dashboard is not required for this individual assignment.

## 4. Dataset Quality Checklist

Apply the relevant checks to each assignment dataset:

- **Source and scope:** origin, coverage, period and record unit.
- **Meaning and types:** field dictionary, units/currency and null meaning.
- **Uniqueness and relationships:** meaningful-key duplicates, valid IDs, orphan references and embedded-to-parent relationships.
- **Validity and plausibility:** sensible ranges/dates, allowed statuses and compatible totals; investigate outliers rather than deleting records solely for being unusual.
- **Cleaning trail:** retain raw and cleaned data, reproducible transformations, counts and reasons.
- **Fitness:** explain whether the dataset can support the stated question.

If a check finds nothing, record that result; do not invent errors.

## 5. Submission and academic-integrity rules

- Assignment 1 and Assignment 2 are individual submissions.
- Submit the repository link through the LMS.
- Provide reproducible artefacts, not only screenshots: runnable commands/scripts, results, dataset documentation, model explanation and cleaning evidence.
- Each assignment README should explain the problem, source/preparation, setup/import commands, query order, expected results and limitations.
- Never commit a database connection string. Use environment variables and `.gitignore`.
- The repository must be public or the lecturer must be added as a collaborator; otherwise it may be treated as unsubmitted.
- AI tools are permitted; disclose their use in the README. The student remains responsible for understanding and defending the work.
- Late penalties and deadlines must be checked against the current LMS/instructor instructions.

## 6. Implementation notes (not official requirements)

- Assignment 1 uses a reproducible, explicitly synthetic dataset.
- Embed line items within orders where that relationship is naturally owned by the order; reference independent entities where appropriate.
- Show volume alongside rates and justify minimum-count thresholds.
- Capture outputs from actual MongoDB execution.
