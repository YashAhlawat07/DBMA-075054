# Assignment 1 — MongoDB Basics & Data Preparation

**Student:** Yash Ahlawat · FORE School of Management · PGDM (Big Data Analytics) · BDMA  
**Database:** d2c_store_a1  
**Data:** Synthetic Indian D2C online retail dataset, FY 2025.

## 1. Business context

This assignment uses a fictional Indian direct-to-consumer online store. It demonstrates MongoDB document modelling, embedded documents, references, data preparation, CRUD operations, filtering, indexes and aggregation.

All records are synthetic. No real customers, orders or brands are represented.

## 2. Dataset

The source dataset consists of seven CSV files in data/raw/:

| File | Records |
|---|---:|
| customers.csv | 200 |
| customer_addresses.csv | 252 |
| products.csv | 60 |
| product_specs.csv | 120 |
| orders.csv | 600 |
| order_items.csv | 1,143 |
| reviews.csv | 279 |

The raw CSVs are preserved as the original dataset. The final MongoDB model is represented by four prepared Extended JSON / NDJSON files in data/cleaned/.

**Important:** the seven related CSVs cannot simply be imported separately and expected to become the four nested collections automatically. The prepared NDJSON files already contain the intended document structures and are the Compass import source for the existing model.

## 3. MongoDB database and collections

Database: d2c_store_a1

| Collection | Documents | One document represents |
|---|---:|---|
| customers | 200 | One customer with embedded addresses |
| products | 60 | One product with embedded specifications |
| orders | 600 | One order with embedded payment, shipping and items |
| reviews | 279 | One review with references to a customer, product and order |

Addresses, specifications, payment, shipping and order items are embedded where they naturally belong. Reviews remain separate and reference the related records.

See documentation/sample_documents.md, documentation/data_dictionary.md and documentation/cleaning_log.md.

## 4. How to use this assignment in MongoDB Compass

Follow the beginner-friendly [MongoDB Compass Workflow](documentation/compass_workflow.md).

In summary:

1. Start the local MongoDB Community Server and connect with Compass.
2. Open or create d2c_store_a1.
3. Import the four prepared NDJSON files into their matching collections, if the collections are not already populated.
4. Confirm the expected counts: 200 customers, 60 products, 600 orders and 279 reviews.
5. Inspect embedded documents and references.
6. Demonstrate CRUD using temporary test records only.
7. Use the Documents tab for filters, projections, sorting and counts.
8. Use the Indexes tab to inspect or create indexes.
9. Use the Aggregations tab to build and run aggregation pipelines.
10. Capture genuine screenshots of the actions and outputs.

**Do not re-import data into collections that are already populated.** The prepared documents have stable _id values and a repeat import may produce duplicate-key errors.

## 5. Data cleaning and validation evidence

The existing cleaning log records 57 checks across duplicates, missing values, types, dates, category variants, spelling, numeric ranges, plausibility, identifiers, references, units and business rules.

The recorded result is zero defects before and after preparation. This is reported honestly; no defects were invented. The log also records the transformations and the decision to retain investigated high-value orders.

The original preparation and validator evidence is retained in the repository. The Compass workflow does not independently reproduce all 57 cross-file checks; do not describe it as doing so.

## 6. Existing implementation evidence

The repository contains historical execution artefacts from the original implementation:

- MongoDB setup, validation and load output.
- CRUD demonstration output.
- Find-query output.
- Relationship-query output.
- Exported MongoDB result groups.
- Verification report showing 18/18 comparisons passed.
- Data dictionary, sample documents, relationship diagram and report.

These artefacts are preserved as evidence of the original executed implementation. The original automated workflow used Python and MongoDB Shell JavaScript. The student's preferred practical workflow is now Compass-first.

## 7. Important requirement still to resolve

The official Assignment 1 instructions explicitly request **runnable creation, insertion and query commands**, as well as outputs. Compass can perform many operations graphically, but screenshots and saved GUI pipelines may not satisfy a literal requirement for runnable commands.

This Compass-first guide therefore improves practical accessibility but does **not yet prove** that the runnable-command requirement has been satisfied in the form expected by the lecturer. Confirm whether Compass-based saved pipelines and import steps are accepted, or whether a MongoDB command interface is required.

## 8. Limitations

- Synthetic data, not observations from a real retailer.
- One calendar year (2025).
- No historical product-price tracking.
- No GST breakdown.
- Review text is templated.
- Review counts per product are relatively small.

## 9. AI-use disclosure

AI assistance was used for research, planning, dataset preparation, MongoDB examples, documentation and debugging. The student is responsible for understanding the dataset, model, operations and results and must be able to explain and defend the submitted work.
