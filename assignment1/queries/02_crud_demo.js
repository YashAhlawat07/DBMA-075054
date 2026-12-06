// 02_crud_demo.js -- insertOne / findOne / validation rejection / updateOne / deleteOne on a TEMPORARY customer.
// The temporary document is removed at the end so collection counts return to the loaded values (200).
// Run: mongosh --quiet --file assignment1/queries/02_crud_demo.js
const d = db.getSiblingDB('d2c_store_a1');
const hdr = (t) => print('\n=== ' + t + ' ===');

hdr('E1. countDocuments before');
print('customers =', d.customers.countDocuments({}));

hdr('E2. insertOne -- add a new (synthetic) customer with one embedded address');
printjson(d.customers.insertOne({
  _id: 'C0201', full_name: 'Test Customer', email: 'test.customer201@example.com', tier: 'Regular',
  signup_date: new Date('2025-12-01T00:00:00Z'),
  addresses: [{ label: 'Home', line1: '1 Demo Road', city: 'Delhi', state: 'Delhi', pincode: '110001', is_default: true }]
}));

hdr('E3. findOne -- read it back by _id');
printjson(d.customers.findOne({ _id: 'C0201' }));

hdr('E4. Schema validation -- an invalid insert (tier "Platinum", 5-digit pincode) must be REJECTED');
try {
  d.customers.insertOne({ _id: 'C0202', full_name: 'Bad Record', email: 'bad@example.com', tier: 'Platinum',
    signup_date: new Date('2025-12-01T00:00:00Z'),
    addresses: [{ label: 'Home', line1: 'x', city: 'Delhi', state: 'Delhi', pincode: '1100', is_default: true }] });
  print('UNEXPECTED: insert succeeded');
} catch (e) { print('Rejected as expected: code', e.code, '-', e.codeName); }

hdr('E5. Unique index -- duplicate email must be REJECTED');
try {
  d.customers.insertOne({ _id: 'C0203', full_name: 'Dup Email', email: 'test.customer201@example.com', tier: 'Regular',
    signup_date: new Date('2025-12-01T00:00:00Z'),
    addresses: [{ label: 'Home', line1: 'x', city: 'Delhi', state: 'Delhi', pincode: '110001', is_default: true }] });
  print('UNEXPECTED: insert succeeded');
} catch (e) { print('Rejected as expected: code', e.code, '-', e.codeName); }

hdr('E6. updateOne -- upgrade tier and add a second embedded address with $push');
printjson(d.customers.updateOne({ _id: 'C0201' }, { $set: { tier: 'Silver' },
  $push: { addresses: { label: 'Work', line1: '2 Demo Lane', city: 'Delhi', state: 'Delhi', pincode: '110002', is_default: false } } }));
printjson(d.customers.findOne({ _id: 'C0201' }, { tier: 1, 'addresses.label': 1 }));

hdr('E7. insertMany -- two temporary products in one call, then deleteMany to clean up');
printjson(d.products.insertMany([
  { _id: 'P9001', sku: 'SKU-9001', name: 'Demo Notebook', category: 'Books', brand: 'Demo', price_inr: 149.0, stock_units: 10, listed_on: new Date('2025-12-01T00:00:00Z'), is_active: true, specs: { pages: 100 } },
  { _id: 'P9002', sku: 'SKU-9002', name: 'Demo Pen', category: 'Books', brand: 'Demo', price_inr: 49.0, stock_units: 20, listed_on: new Date('2025-12-01T00:00:00Z'), is_active: true, specs: { pages: 1 } }
]).insertedIds);
print('products with brand "Demo":', d.products.countDocuments({ brand: 'Demo' }));
printjson(d.products.deleteMany({ brand: 'Demo' }));

hdr('E8. deleteOne -- remove the temporary customer; counts return to loaded values');
printjson(d.customers.deleteOne({ _id: 'C0201' }));
print('customers =', d.customers.countDocuments({}), '| products =', d.products.countDocuments({}));
