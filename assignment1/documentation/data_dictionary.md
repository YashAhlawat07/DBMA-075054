# Data Dictionary — `d2c_store_a1` (SYNTHETIC data)

All monetary values are in Indian Rupees (INR). All dates are calendar dates stored as BSON Date at 00:00 UTC. Naming: `snake_case`, `_inr` suffix for money, `_pct` for percentages, `_date`/`_on` for dates, `_id` / `*_id` for identifiers.

## Collection `customers`

| Field | Description | Type | Unit | Allowed values | Missing/null valid? | Example | Validation rule |
|---|---|---|---|---|---|---|---|
| _id | Customer identifier (primary key) | string | - | C + 4 digits | No | C0001 | Regex ^C\d{4}$; unique |
| full_name | Customer's synthetic full name | string | - | free text, >= 2 chars | No | Rahul Bose | minLength 2 |
| email | Contact email (reserved example.com domain) | string | - | valid email, lower-case | No | rahul.bose1@example.com | Regex; unique index |
| tier | Loyalty tier | string (enum) | - | Regular, Silver, Gold | No | Regular | enum |
| signup_date | Date the account was created | date (UTC midnight) | calendar date | 2023-01-01 .. 2025-09-30 | No | 2025-06-19 | Must be <= first order_date |
| addresses | Saved addresses (embedded, 1-2) | array of objects | - | 1 or 2 items | No (minItems 1) | [{...}] | Exactly one is_default = true |
| addresses[].label | Address label | string (enum) | - | Home, Work | No | Home | - |
| addresses[].line1 | Street line | string | - | free text | No | 210 Market Road | - |
| addresses[].city / .state | City and state | string | - | 12 cities / 11 states in dataset | No | Kolkata / West Bengal | Canonical spelling list |
| addresses[].pincode | Indian postal code | string | - | 6 digits | No | 700655 | Regex ^\d{6}$ (string keeps leading zeros) |
| addresses[].is_default | Default address flag | boolean | - | true/false | No | true | bool |

## Collection `products`

| Field | Description | Type | Unit | Allowed values | Missing/null valid? | Example | Validation rule |
|---|---|---|---|---|---|---|---|
| _id | Product identifier (primary key) | string | - | P + 4 digits | No | P0001 | Regex ^P\d{4}$; unique |
| sku | Stock-keeping unit code | string | - | SKU- + 4 digits | No | SKU-0001 | Unique index |
| name | Product display name (brand + product type) | string | - | free text | No | Voltra Earbuds | - |
| category | Top-level category | string (enum) | - | Electronics, Home & Kitchen, Fashion, Beauty, Books, Sports | No | Electronics | enum |
| brand | Brand (fictional) | string | - | free text | No | Voltra | Equals first word of name |
| price_inr | Current list price | double | INR (Rs), incl. tax | > 0, <= 2 decimals | No | 2499 | exclusiveMinimum 0 |
| stock_units | Units in stock at export time | int | units | >= 0 | No | 120 | minimum 0 |
| listed_on | Date product was listed | date | calendar date | before FY 2025 start | No | 2024-08-11 | - |
| is_active | Product currently sold | boolean | - | true/false | No | true | bool |
| specs | Category-specific attributes (flexible sub-document) | object | varies | Electronics: warranty_months, colour; Home & Kitchen: material, capacity_litres; Fashion: size, colour; Beauty: volume_ml, skin_type; Books: pages, language; Sports: weight_kg, colour | Keys differ by category - by design | {warranty_months: 12, colour: 'Black'} | object; numeric keys stored as numbers |

## Collection `orders`

| Field | Description | Type | Unit | Allowed values | Missing/null valid? | Example | Validation rule |
|---|---|---|---|---|---|---|---|
| _id | Order identifier (primary key) | string | - | O + 6 digits | No | O000005 | Regex ^O\d{6}$; unique |
| customer_id | Reference to customers._id | string | - | existing customer | No | C0001 | No broken reference |
| order_date | Date the order was placed | date | calendar date | 2025-01-01 .. 2025-12-31 | No | 2025-03-14 | >= customer.signup_date |
| status | Order lifecycle status | string (enum) | - | Placed, Shipped, Delivered, Cancelled, Returned | No | Delivered | enum |
| payment.method | Payment method | string (enum) | - | UPI, Credit Card, Debit Card, Net Banking, COD | No | UPI | enum |
| payment.status | Payment state | string (enum) | - | Paid, Pending, Refunded, Voided | No | Paid | Must be compatible with order status |
| shipping.city / .state / .pincode | Shipping address snapshot (embedded copy) | string | - | must equal one of the customer's saved addresses | No | Kolkata / West Bengal / 700655 | 6-digit pincode |
| shipping.fee_inr | Shipping charged | double | INR | 0 or 49 | No | 49 | 0 if subtotal >= 999 else 49 |
| items | Order lines (embedded array) | array of objects | - | >= 1 item | No | [{...}] | No product repeated within an order |
| items[].line_no | Line sequence within the order | int | - | >= 1 | No | 1 | (order, line_no) unique |
| items[].product_id | Reference to products._id | string | - | existing product | No | P0055 | No broken reference |
| items[].quantity | Units bought | int | units | 1 .. 10 | No | 2 | minimum 1, maximum 10 |
| items[].unit_price_inr | Unit price at order time | double | INR | = catalogue price (no price history kept) | No | 2499 | equal to product price |
| items[].discount_pct | Line discount | int | percent | 0 .. 50 (observed 0,5,10,15,20) | No | 10 | minimum 0, maximum 50 |
| items[].line_total_inr | Net line amount | double | INR | >= 0 | No | 4498.2 | = quantity x unit_price x (1 - discount/100), rounded to 0.01 |
| subtotal_inr | Sum of line totals | double | INR | >= 0 | No | 4498.2 | = sum(items.line_total_inr) |
| total_amount_inr | Amount payable = subtotal + shipping | double | INR | >= 0 | No | 4498.2 | = subtotal_inr + shipping.fee_inr |
| delivered_date | Date delivered | date | calendar date | 0..30 days after order_date | Yes - field is omitted unless status is Delivered or Returned | 2025-03-19 | Present iff status in (Delivered, Returned) |

## Collection `reviews`

| Field | Description | Type | Unit | Allowed values | Missing/null valid? | Example | Validation rule |
|---|---|---|---|---|---|---|---|
| _id | Review identifier (primary key) | string | - | R + 5 digits | No | R00001 | Regex ^R\d{5}$; unique |
| product_id | Reference to products._id | string | - | existing product | No | P0047 | Product must be in the referenced order |
| customer_id | Reference to customers._id | string | - | existing customer | No | C0012 | Must equal the order's customer |
| order_id | Reference to orders._id | string | - | a Delivered order | No | O000101 | Unique with product_id |
| rating | Star rating | int | stars | 1 .. 5 | No | 4 | minimum 1, maximum 5 |
| review_text | Review comment (templated synthetic text) | string | - | free text | Yes (optional) | Good product, minor issues only. | - |
| review_date | Date review posted | date | calendar date | >= delivered_date | No | 2025-04-02 | - |
