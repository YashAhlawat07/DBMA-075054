// 05_export_results.js -- export key MongoDB results to JSON so they can be independently re-computed from the raw CSVs
// (see scripts/04_verify_outputs.py).  Run: mongosh --quiet --file assignment1/queries/05_export_results.js
const fs = require('fs');
const d = db.getSiblingDB('d2c_store_a1');
const r = {};
['customers', 'products', 'orders', 'reviews'].forEach(c => r['count_' + c] = d.getCollection(c).countDocuments({}));
r.embedded_items = d.orders.aggregate([{ $unwind: '$items' }, { $count: 'n' }]).toArray()[0].n;
r.embedded_addresses = d.customers.aggregate([{ $unwind: '$addresses' }, { $count: 'n' }]).toArray()[0].n;
r.status_counts = Object.fromEntries(d.orders.aggregate([{ $group: { _id: '$status', n: { $sum: 1 } } }]).toArray().map(x => [x._id, x.n]));
r.f1_electronics = d.products.countDocuments({ category: 'Electronics' });
r.f3 = d.orders.countDocuments({ status: 'Delivered', 'payment.method': 'UPI', total_amount_inr: { $gte: 20000 }, order_date: { $gte: new Date('2025-07-01T00:00:00Z') } });
r.f4 = d.orders.countDocuments({ status: { $in: ['Cancelled', 'Returned'] }, 'payment.method': { $in: ['Credit Card', 'Debit Card'] } });
r.f8_bengaluru = d.orders.countDocuments({ 'shipping.city': 'Bengaluru' });
r.f9_p0055 = d.orders.countDocuments({ 'items.product_id': 'P0055' });
r.f10_elemmatch = d.orders.countDocuments({ items: { $elemMatch: { quantity: { $gte: 3 }, discount_pct: { $gt: 0 } } } });
r.f10_nonelem = d.orders.countDocuments({ 'items.quantity': { $gte: 3 }, 'items.discount_pct': { $gt: 0 } });
r.f11_no_delivered_date = d.orders.countDocuments({ delivered_date: { $exists: false } });
r.l2_category_revenue = Object.fromEntries(d.orders.aggregate([
  { $match: { status: 'Delivered' } }, { $unwind: '$items' },
  { $lookup: { from: 'products', localField: 'items.product_id', foreignField: '_id', as: 'p' } }, { $unwind: '$p' },
  { $group: { _id: '$p.category', units: { $sum: '$items.quantity' }, revenue_inr: { $sum: '$items.line_total_inr' } } }
]).toArray().map(x => [x._id, { units: x.units, revenue_inr: Math.round(x.revenue_inr * 100) / 100 }]));
r.total_order_value_inr = Math.round(d.orders.aggregate([{ $group: { _id: null, t: { $sum: '$total_amount_inr' } } }]).toArray()[0].t * 100) / 100;
r.l4_top = d.reviews.aggregate([{ $group: { _id: '$product_id', reviews: { $sum: 1 }, avg: { $avg: '$rating' } } }, { $match: { reviews: { $gte: 5 } } },
  { $project: { reviews: 1, avg_rating: { $round: ['$avg', 2] } } }, { $sort: { avg_rating: -1, reviews: -1, _id: 1 } }, { $limit: 5 }]).toArray();
fs.writeFileSync('assignment1/outputs/mongo_results.json', JSON.stringify(r, null, 2));
print('exported', Object.keys(r).length, 'result groups to assignment1/outputs/mongo_results.json');
