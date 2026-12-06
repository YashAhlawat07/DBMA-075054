# Assignment 1 — MongoDB Compass Workflow

**Purpose:** This guide describes how to inspect, import, operate and document Assignment 1 using MongoDB Compass. It is written for a student whose taught interface is Compass; it does not assume Python or JavaScript knowledge.

**Database:** `d2c_store_a1`  
**Source data:** seven synthetic CSV files in `data/raw/`  
**Prepared MongoDB documents:** four Extended JSON / NDJSON files in `data/cleaned/`

## 1. Understand the two data formats

The seven CSV files are the original source dataset:

- `customers.csv`
- `customer_addresses.csv`
- `products.csv`
- `product_specs.csv`
- `orders.csv`
- `order_items.csv`
- `reviews.csv`

The final MongoDB model has four collections. The files in `data/cleaned/` already contain the prepared MongoDB documents, including embedded addresses, product specifications, payment and shipping objects, and order-item arrays:

- `customers.ndjson`
- `products.ndjson`
- `orders.ndjson`
- `reviews.ndjson`

**Important:** importing the seven CSV files individually does not automatically combine them into the four nested collections. For the existing model, import the four prepared NDJSON files. Keep the seven raw CSV files in the repository as the original dataset and data-preparation source.

## 2. Connect and create the database in Compass

1. Start the local MongoDB Community Server on your computer.
2. Open MongoDB Compass.
3. Connect to your local deployment (normally `mongodb://localhost:27017`).
4. Select **Create Database**.
5. Enter database name `d2c_store_a1` and an initial collection name such as `customers`.
6. Create the database.

If the database already exists and contains the four populated collections, do not drop it or recreate it just to follow this guide.

## 3. Import the prepared documents

For each collection:

1. Open database `d2c_store_a1`.
2. Open the matching collection (create it if it does not exist).
3. Choose **Add Data → Import JSON or CSV file**.
4. Select the matching `.ndjson` file from `assignment1/data/cleaned/`.
5. Choose JSON as the file type. The file contains one JSON document per line.
6. Review the import preview, then import.
7. Confirm the document count.

Expected final counts:

| Collection | Expected documents |
|---|---:|
| customers | 200 |
| products | 60 |
| orders | 600 |
| reviews | 279 |

**Do not import the same file twice into an already populated collection.** The documents use stable business identifiers as `_id`; a repeated import can produce duplicate-key errors.

The prepared files use MongoDB Extended JSON for dates. Check the import preview and inspect a date field after import to confirm that it is stored as a Date rather than plain text.

## 4. Inspect the document model

Open each collection's **Documents** tab.

- `customers`: one customer document with an `addresses` array.
- `products`: one product document with a `specs` object.
- `orders`: one order document with `payment`, `shipping`, and an `items` array.
- `reviews`: one review document with `product_id`, `customer_id`, and `order_id` references.

Use the sample documents and data dictionary in this folder to understand each field.

## 5. Demonstrate CRUD in Compass

Use a clearly identified test record for insert/update/delete demonstrations. Do not modify or delete the original dataset records.

- **Create:** use **Add Data → Insert Document** to add a temporary test document with a unique test ID.
- **Read:** use the Filter bar to find that document.
- **Update:** select the document and use the edit control to change a harmless test field.
- **Delete:** delete only the temporary test document.
- Recheck the collection count and confirm that the original records remain unchanged.

Capture screenshots of the inserted test document, the update, and the final deletion/count. Avoid screenshots containing connection credentials.

## 6. Demonstrate filters, projection, sorting and counts

In the collection's **Documents** tab:

- Enter a MongoDB filter document in the **Filter** bar.
- Use **Project** to choose which fields to display.
- Use **Sort** to order the results.
- Use **Limit** to restrict the number of displayed documents.
- Use the document count shown by Compass, or the count option where available.

Example filters:

Find Gold-tier customers:

```json
{ "tier": "Gold" }
```

Find Electronics products:

```json
{ "category": "Electronics" }
```

Find delivered orders:

```json
{ "status": "Delivered" }
```

Find reviews rated 5:

```json
{ "rating": 5 }
```

Find products priced above ₹5,000:

```json
{ "price_inr": { "$gt": 5000 } }
```

These are MongoDB query documents entered into Compass, not Python or JavaScript programs.

## 7. Demonstrate indexes

1. Open a collection.
2. Select its **Indexes** tab.
3. Review the existing indexes.
4. Use **Create Index** to add an index on a suitable field, for example `email` in `customers`.
5. If creating a unique index, first check that the field values are unique.
6. Capture the index name and key pattern.

Do not create a second index with the same key pattern. The original implementation already records indexes on customer email, product SKU/category, order customer/status/item product, and review references.

## 8. Demonstrate aggregation

1. Open the relevant collection.
2. Select **Aggregations**.
3. Add pipeline stages one at a time.
4. Run the pipeline and inspect the result.
5. Save the pipeline or capture screenshots of the stages and output.

Useful stages for this assignment include:

- `$match` — filter documents.
- `$unwind` — expand an array into individual rows.
- `$group` — calculate totals, averages and counts.
- `$sort` — order results.
- `$project` — select or calculate output fields.
- `$lookup` — combine documents from another collection using a reference.

Business questions to demonstrate:

1. How many orders fall into each order status?
2. What is delivered revenue by product category?
3. Which products have the highest average rating, with a minimum of five reviews?
4. Which customers have placed the most orders?

For questions involving more than one collection, use a `$lookup` stage in the Aggregations tab and explain the matching fields.

## 9. Data-quality and validation evidence

The existing cleaning log records 57 checks against the raw CSVs and prepared documents. It reports zero defects before and after preparation; this is a valid finding and must not be changed to invent errors.

The log also records the transformations and the embedding of addresses, specifications and order items. Retain the raw CSV files and the prepared NDJSON files together so the source and final document forms are both available.

Compass collection validation can be inspected or configured through the collection's validation controls where available. A Compass validation screenshot is additional evidence; it does not, by itself, reproduce all 57 cross-file checks in the cleaning log.

## 10. Evidence to capture

Capture genuine screenshots from your own Compass session:

- Connected local deployment and database name.
- Four collection names and document counts.
- One representative document from each collection.
- One embedded array/object example.
- One example of references between collections.
- CRUD demonstration using a temporary test document.
- At least three useful filters and their results.
- Indexes tab showing the indexes.
- Aggregation pipeline stages and results.
- Collection validation settings, if configured.

Keep screenshots in an `assignment1/evidence/` folder or another clearly named evidence folder. Do not use illustrative or fabricated screenshots as proof of execution.

## 11. Important compliance gap to resolve

The official assignment instructions explicitly ask for **runnable creation, insertion and query commands**, plus outputs. Compass provides graphical database creation, imports, filters and aggregation pipelines, but screenshots of graphical actions may not fully satisfy a literal requirement for runnable commands.

This guide therefore supports a Compass-first practical workflow, but the command requirement must still be checked with the lecturer or satisfied using an approved MongoDB command interface if required. Do not claim that the command requirement is met solely because Compass screenshots exist.

## 12. Current status

This is a workflow guide, not proof that every step has been repeated on a clean machine. The existing database outputs and document counts were previously captured by the original implementation. The Compass import and evidence steps must be checked in the user's local Compass session before marking the revised workflow as fully reproduced.
