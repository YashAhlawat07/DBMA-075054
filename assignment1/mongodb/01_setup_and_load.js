// 01_setup_and_load.js -- create database, collections (with $jsonSchema validation), load cleaned data, create indexes.
// Run from repo root:  mongosh --quiet --file assignment1/mongodb/01_setup_and_load.js
// Idempotent: drops and recreates the database `d2c_store_a1`.
const fs = require('fs');
const dbname = 'd2c_store_a1';
const d = db.getSiblingDB(dbname);
d.dropDatabase();

const money = { bsonType: ['double', 'int', 'decimal'], minimum: 0, description: 'INR amount, >= 0' };
const idStr = (re) => ({ bsonType: 'string', pattern: re });

d.createCollection('customers', { validator: { $jsonSchema: {
  bsonType: 'object',
  required: ['_id', 'full_name', 'email', 'tier', 'signup_date', 'addresses'],
  properties: {
    _id: idStr('^C\\d{4}$'), full_name: { bsonType: 'string', minLength: 2 },
    email: { bsonType: 'string', pattern: '^[^@\\s]+@[^@\\s]+\\.[a-z]{2,}$' },
    tier: { enum: ['Regular', 'Silver', 'Gold'] }, signup_date: { bsonType: 'date' },
    addresses: { bsonType: 'array', minItems: 1, items: { bsonType: 'object',
      required: ['label', 'line1', 'city', 'state', 'pincode', 'is_default'],
      properties: { pincode: idStr('^\\d{6}$'), is_default: { bsonType: 'bool' } } } } } } } });

d.createCollection('products', { validator: { $jsonSchema: {
  bsonType: 'object',
  required: ['_id', 'sku', 'name', 'category', 'brand', 'price_inr', 'stock_units', 'listed_on', 'is_active', 'specs'],
  properties: {
    _id: idStr('^P\\d{4}$'), sku: idStr('^SKU-\\d{4}$'), name: { bsonType: 'string' },
    category: { enum: ['Electronics', 'Home & Kitchen', 'Fashion', 'Beauty', 'Books', 'Sports'] },
    price_inr: { bsonType: ['double', 'int'], exclusiveMinimum: true, minimum: 0 },
    stock_units: { bsonType: 'int', minimum: 0 }, listed_on: { bsonType: 'date' },
    is_active: { bsonType: 'bool' }, specs: { bsonType: 'object' } } } } });

d.createCollection('orders', { validator: { $jsonSchema: {
  bsonType: 'object',
  required: ['_id', 'customer_id', 'order_date', 'status', 'payment', 'shipping', 'items', 'subtotal_inr', 'total_amount_inr'],
  properties: {
    _id: idStr('^O\\d{6}$'), customer_id: idStr('^C\\d{4}$'), order_date: { bsonType: 'date' },
    status: { enum: ['Placed', 'Shipped', 'Delivered', 'Cancelled', 'Returned'] },
    payment: { bsonType: 'object', required: ['method', 'status'], properties: {
      method: { enum: ['UPI', 'Credit Card', 'Debit Card', 'Net Banking', 'COD'] },
      status: { enum: ['Paid', 'Pending', 'Refunded', 'Voided'] } } },
    shipping: { bsonType: 'object', required: ['city', 'state', 'pincode', 'fee_inr'] },
    items: { bsonType: 'array', minItems: 1, items: { bsonType: 'object',
      required: ['line_no', 'product_id', 'quantity', 'unit_price_inr', 'discount_pct', 'line_total_inr'],
      properties: { quantity: { bsonType: 'int', minimum: 1, maximum: 10 },
                    discount_pct: { bsonType: 'int', minimum: 0, maximum: 50 }, line_total_inr: money } } },
    subtotal_inr: money, total_amount_inr: money, delivered_date: { bsonType: 'date' } } } } });

d.createCollection('reviews', { validator: { $jsonSchema: {
  bsonType: 'object',
  required: ['_id', 'product_id', 'customer_id', 'order_id', 'rating', 'review_date'],
  properties: { _id: idStr('^R\\d{5}$'), rating: { bsonType: 'int', minimum: 1, maximum: 5 }, review_date: { bsonType: 'date' } } } } });

function load(name) {
  const lines = fs.readFileSync(`assignment1/data/cleaned/${name}.ndjson`, 'utf8').split('\n').filter(l => l.trim());
  const docs = lines.map(l => EJSON.parse(l, { relaxed: false }));  // canonical: ints stay Int32, dates become Date
  const r = d.getCollection(name).insertMany(docs);
  print(`${name}: inserted ${Object.keys(r.insertedIds).length} of ${docs.length} documents`);
}
['customers', 'products', 'orders', 'reviews'].forEach(load);

d.customers.createIndex({ email: 1 }, { unique: true });
d.products.createIndex({ category: 1, price_inr: -1 });
d.products.createIndex({ sku: 1 }, { unique: true });
d.orders.createIndex({ customer_id: 1, order_date: -1 });
d.orders.createIndex({ status: 1 });
d.orders.createIndex({ 'items.product_id': 1 });   // multikey index on the embedded array
d.reviews.createIndex({ product_id: 1 });
d.reviews.createIndex({ customer_id: 1 });
d.reviews.createIndex({ order_id: 1, product_id: 1 }, { unique: true });

print('--- collections and counts ---');
d.getCollectionNames().forEach(c => print(c.padEnd(12), d.getCollection(c).countDocuments({})));
print('--- indexes ---');
d.getCollectionNames().forEach(c => print(c.padEnd(12), d.getCollection(c).getIndexes().map(i => i.name).join(', ')));
