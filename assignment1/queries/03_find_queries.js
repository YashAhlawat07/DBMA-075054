// 03_find_queries.js -- filters, multiple conditions, projection, sorting, counts, array/embedded queries.
// Run: mongosh --quiet --file assignment1/queries/03_find_queries.js
const d = db.getSiblingDB('d2c_store_a1');
const hdr = (t) => print('\n=== ' + t + ' ===');

hdr('F1. Basic filter -- products in category "Electronics" (count + first 3)');
print('count =', d.products.countDocuments({ category: 'Electronics' }));
d.products.find({ category: 'Electronics' }, { name: 1, price_inr: 1 }).sort({ _id: 1 }).limit(3).forEach(printjson);

hdr('F2. findOne -- a single customer by _id');
printjson(d.customers.findOne({ _id: 'C0001' }));

hdr('F3. Multiple conditions (AND) -- Delivered, UPI, total_amount_inr >= 20000, ordered in H2 2025');
const f3 = { status: 'Delivered', 'payment.method': 'UPI', total_amount_inr: { $gte: 20000 },
             order_date: { $gte: new Date('2025-07-01T00:00:00Z'), $lt: new Date('2026-01-01T00:00:00Z') } };
print('count =', d.orders.countDocuments(f3));
d.orders.find(f3, { customer_id: 1, order_date: 1, total_amount_inr: 1 }).sort({ total_amount_inr: -1 }).limit(3).forEach(printjson);

hdr('F4. $or / $in -- orders that were Cancelled or Returned, paid by Credit Card or Debit Card');
const f4 = { status: { $in: ['Cancelled', 'Returned'] }, 'payment.method': { $in: ['Credit Card', 'Debit Card'] } };
print('count =', d.orders.countDocuments(f4));
print('Cancelled OR Returned with total > 50000:', d.orders.countDocuments({ $or: [{ status: 'Cancelled' }, { status: 'Returned' }], total_amount_inr: { $gt: 50000 } }));

hdr('F5. Projection -- name, brand, price only (_id suppressed), cheapest 5 products');
d.products.find({}, { _id: 0, name: 1, brand: 1, price_inr: 1 }).sort({ price_inr: 1, name: 1 }).limit(5).forEach(printjson);

hdr('F6. Sorting (multi-key) + limit -- 5 most expensive Fashion products, then by name');
d.products.find({ category: 'Fashion' }, { name: 1, price_inr: 1 }).sort({ price_inr: -1, name: 1 }).limit(5).forEach(printjson);

hdr('F7. countDocuments per order status (one call per status) and distinct()');
['Placed', 'Shipped', 'Delivered', 'Cancelled', 'Returned'].forEach(s => print(s.padEnd(10), d.orders.countDocuments({ status: s })));
print('total orders =', d.orders.countDocuments({}), '| estimatedDocumentCount =', d.orders.estimatedDocumentCount());
print('distinct payment methods:', d.orders.distinct('payment.method').sort().join(', '));
print('distinct product categories:', d.products.distinct('category').sort().join(', '));

hdr('F8. Dot notation on an embedded document -- orders shipped to Bengaluru, Karnataka');
print('count =', d.orders.countDocuments({ 'shipping.city': 'Bengaluru', 'shipping.state': 'Karnataka' }));

hdr('F9. Array of embedded documents -- orders containing product P0055 (uses the multikey index)');
print('count =', d.orders.countDocuments({ 'items.product_id': 'P0055' }));

hdr('F10. $elemMatch -- the SAME line item has quantity >= 3 AND discount_pct > 0');
const f10 = { items: { $elemMatch: { quantity: { $gte: 3 }, discount_pct: { $gt: 0 } } } };
print('with $elemMatch (same line) =', d.orders.countDocuments(f10));
print('without $elemMatch (conditions may hit different lines) =', d.orders.countDocuments({ 'items.quantity': { $gte: 3 }, 'items.discount_pct': { $gt: 0 } }));

hdr('F11. $exists / missing field -- orders with no delivered_date, by status');
print('orders without delivered_date =', d.orders.countDocuments({ delivered_date: { $exists: false } }));
printjson(d.orders.aggregate([{ $match: { delivered_date: { $exists: false } } }, { $group: { _id: '$status', n: { $sum: 1 } } }, { $sort: { _id: 1 } }]).toArray());

hdr('F12. Regex + array filter -- customers whose email starts with "aarav." and who have 2 saved addresses');
print('count =', d.customers.countDocuments({ email: /^aarav\./, addresses: { $size: 2 } }));

hdr('F13. Nested spec query -- Sports products with specs.weight_kg >= 5');
d.products.find({ category: 'Sports', 'specs.weight_kg': { $gte: 5 } }, { _id: 1, name: 1, 'specs.weight_kg': 1 }).sort({ _id: 1 }).forEach(printjson);
