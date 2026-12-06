# Assignment 1 — MongoDB Basics & Data Preparation

**Student:** Yash Ahlawat · FORE School of Management, PGDM (Big Data Analytics) · BDMA
**Status:** Implemented and executed locally; see `../documentation/verification_register.md`. Deadline: TBC on LMS.

## 1. Business context
A **synthetic** direct-to-consumer Indian online store (FY 2025). The data lets us demonstrate document modelling (embedding vs referencing), cleaning/validation and MongoDB query basics on realistic related entities.

## 2. Data source / generation method
Entirely **SYNTHETIC**. `scripts/01_generate_raw_data.py` (seed `20250101`) writes flat CSVs to `data/raw/`. Rules and assumptions are in the report (section 2). No real people, orders or brands are represented.

## 3. What one document represents
`customers` (one customer + embedded addresses) · `products` (one catalogue item + embedded specs) · `orders` (one order + embedded payment, shipping, lines) · `reviews` (one review of one product in one delivered order).

## 4. Data preparation
`scripts/02_clean_validate.py` runs 50+ checks on raw data, applies cleaning/typing/restructuring, writes `data/cleaned/*.ndjson`, re-runs all checks, and writes `documentation/cleaning_log.md` + `outputs/cleaning_log.json`. `scripts/03_test_validators.py` proves the checks can detect defects. Result on this data: **0 defects found before and after** (reported as found; none injected).

## 5. Database setup (PowerShell)
Requirements: Python 3.12, `pip install pymongo matplotlib reportlab` (pymongo is only needed for later assignments; reports need matplotlib/reportlab), MongoDB Community Server 8.x and `mongosh`.
```powershell
# portable MongoDB used during development (not committed): tools\mongodb\...\bin\mongod.exe
.\tools\mongodb\mongodb-win32-x86_64-windows-8.0.4\bin\mongod.exe --dbpath .mongo-data --bind_ip 127.0.0.1 --port 27017
```
No credentials are needed or committed; the database is local only. Database name: `d2c_store_a1`.

## 6. Import and query execution order
One command from the repo root (with `mongod` running):
```powershell
powershell -ExecutionPolicy Bypass -File assignment1/run_all.ps1
python assignment1/scripts/05_build_docs.py      # data dictionary, diagram, report (md + PDF)
```
Order: `01_generate_raw_data.py` → `02_clean_validate.py` → `03_test_validators.py` → `mongodb/01_setup_and_load.js` → `queries/02_crud_demo.js` → `queries/03_find_queries.js` → `queries/04_relationship_queries.js` → `queries/05_export_results.js` → `04_verify_outputs.py`.

## 7. Expected outputs
200 customers · 60 products · 600 orders (1,143 embedded lines) · 279 reviews; `verification_report.txt` ends with `RESULT 18/18 comparisons passed`. Captured mongosh outputs are in `outputs/*.txt`. (A harmless mongosh warning about `AppData\Roaming\mongodb` appears in sandboxed runs.)

## 8. Limitations
Synthetic, single year, no price history, no tax breakdown, templated review text, small review counts per product. See report section 8.

## 9. File structure
```
assignment1/
  data/raw/*.csv              preserved synthetic raw export (7 files)
  data/cleaned/*.ndjson       MongoDB Extended JSON documents (4 collections)
  scripts/                    generate, clean+validate, validator self-test, verify, build docs
  mongodb/01_setup_and_load.js
  queries/02..05_*.js
  outputs/                    genuine captured outputs, cleaning log, verification report
  diagrams/relationship_diagram.png
  documentation/              data_dictionary, sample_documents, cleaning_log, domain, viva prep
  reports/assignment1_report.{md,pdf}
  run_all.ps1
```

## 10. AI-use disclosure
An AI assistant (Antigravity, Claude) was used for requirement research, the generator/cleaning/query scripts, debugging and drafting the report and viva notes. All scripts were executed and outputs captured from real runs; I am responsible for understanding and defending every result.
