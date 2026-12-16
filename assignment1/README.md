# Assignment 1 — MongoDB Basics & Data Preparation

**Student:** Yash Ahlawat  
**Roll number:** 075054  
**Institution:** FORE School of Management  
**Programme:** PGDM (BDA)  
**Status:** Implemented and tested locally; final visual and clean-machine review pending.

## 1. Business context
A **synthetic** direct-to-consumer Indian online store (FY 2025). The data demonstrates document modelling (embedding vs referencing), cleaning/validation and MongoDB query basics on realistic related entities.

## 2. Data source and generation
The dataset is entirely **synthetic**. The seeded generator writes flat CSVs to data/raw/. Generation rules and assumptions are documented in the report. No real people, orders or brands are represented.

## 3. What one document represents
- customers: one customer with embedded addresses.
- products: one catalogue item with embedded specifications.
- orders: one order with embedded payment, shipping and line items.
- reviews: one review of one product in one delivered order.

## 4. Data preparation
The cleaning workflow runs 50+ checks on raw data, applies cleaning, typing and restructuring, writes MongoDB Extended JSON documents, re-runs checks and writes the cleaning log. Validator tests check whether injected defects are detected. On the supplied generated data, zero defects were found before and after cleaning; this is not represented as evidence of naturally occurring defects.

## 5. Database setup (PowerShell)
Requirements: Python 3.12, MongoDB Community Server 8.x and mongosh.

~~~powershell
# Start the portable MongoDB server used during development (binary is not committed).
.\tools\mongodb\mongodb-win32-x86_64-windows-8.0.4\bin\mongod.exe --dbpath .mongo-data --bind_ip 127.0.0.1 --port 27017
~~~

No credentials are required for the local development database. Database name: d2c_store_a1.

## 6. Import and query execution order
From the repository root, with MongoDB running:

~~~powershell
powershell -ExecutionPolicy Bypass -File assignment1/run_all.ps1
python assignment1/scripts/05_build_docs.py
~~~

The workflow runs generation → cleaning/validation → validator tests → MongoDB setup/load → CRUD and find queries → relationship queries → output export → reconciliation. The documentation builder generates the data dictionary, diagram and report artefacts.

## 7. Expected outputs
The recorded run produced 200 customers, 60 products, 600 orders (with 1,143 embedded lines) and 279 reviews. The verification output records **18/18 comparisons passed**. Captured MongoDB outputs are stored under outputs/.

## 8. Limitations
The dataset is synthetic, covers one year, has no price history or tax breakdown, uses templated review text and has relatively small review counts per product. See the report for the full discussion.

## 9. Artefact map

~~~text
assignment1/
  data/raw/                 Synthetic raw CSV files
  data/cleaned/             MongoDB Extended JSON documents
  scripts/                  Generation, cleaning, validator tests and verification
  mongodb/                  MongoDB setup and load
  queries/                  CRUD, find and relationship queries
  outputs/                  Captured outputs and verification report
  diagrams/                 Relationship diagram
  documentation/            Data dictionary, sample documents, cleaning log and viva prep
  reports/                  Markdown and PDF report
  run_all.ps1               Reproducible workflow entry point
~~~

## 10. AI-use disclosure
AI assistants were used to support requirement research, script development, debugging and drafting the report and viva notes. The scripts were executed and outputs captured from local runs. The student is responsible for understanding and defending the work.

## 11. Remaining review
- [ ] Review the PDF visually, page by page.
- [ ] Reproduce the workflow on a clean machine and confirm all setup instructions.
