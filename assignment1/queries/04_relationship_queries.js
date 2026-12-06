// 04_relationship_queries.js -- $lookup / $unwind / $group across the referenced collections.
// Referenced links: orders.customer_id -> customers._id ; orders.items[].product_id -> products._id ;
//                   reviews.{customer_id, product_id, order_id} -> customers / products / orders.
// Run: mongosh --quiet --file assignment1/queries/04_relationship_queries.js
const d = db.getSiblingDB('d2c_store_a1');
const hdr = (t) => print('\n=== ' + t + ' ===');

hdr('L1. Many-to-one $lookup -- order O000005 with its customer (name, tier, city)');
d.orders.aggregate([
  { $match: { _id: 'O000005' } },
  { $lookup: { from: 'customers', localField: 'customer_id', foreignField: '_id', as: 'customer' } },
  { $unwind: '$customer' },
  { $project: { _id: 1, status: 1, total_amount_inr: 1, 'customer.full_name': 1, 'customer.tier': 1, ship_city: '$shipping.city' } }
]).forEach(printjson);

hdr('L2. Many-to-many via embedded items -- revenue by product category (net of discount, Delivered orders only)');
// order of stages: filter orders first (cheap, uses the status index) -> explode items -> join product -> group
d.orders.aggregate([
  { $match: { status: 'Delivered' } },
  { $unwind: '$items' },
  { $lookup: { from: 'products', localField: 'items.product_id', foreignField: '_id', as: 'p' } },
  { $unwind: '$p' },
  { $group: { _id: '$p.category', units: { $sum: '$items.quantity' }, order_lines: { $sum: 1 }, revenue_inr: { $sum: '$items.line_total_inr' } } },
  { $set: { revenue_inr: { $round: ['$revenue_inr', 2] } } },
  { $sort: { revenue_inr: -1 } }
]).forEach(printjson);

hdr('L3. One-to-many $lookup -- Gold customers with their order count and delivered spend (top 5 by spend)');
d.customers.aggregate([
  { $match: { tier: 'Gold' } },
  { $lookup: { from: 'orders', localField: '_id', foreignField: 'customer_id', as: 'orders' } },
  { $project: { full_name: 1, orders_n: { $size: '$orders' },
      delivered_spend_inr: { $round: [{ $sum: { $map: { input: { $filter: { input: '$orders', as: 'o', cond: { $eq: ['$$o.status', 'Delivered'] } } }, as: 'x', in: '$$x.total_amount_inr' } } }, 2] } } },
  { $sort: { delivered_spend_inr: -1, _id: 1 } }, { $limit: 5 }
]).forEach(printjson);

hdr('L4. Referenced reviews -- average rating per product, only products with >= 5 reviews (volume floor), top 5');
d.reviews.aggregate([
  { $group: { _id: '$product_id', reviews: { $sum: 1 }, avg_rating: { $avg: '$rating' } } },
  { $match: { reviews: { $gte: 5 } } },
  { $lookup: { from: 'products', localField: '_id', foreignField: '_id', as: 'p' } },
  { $unwind: '$p' },
  { $project: { name: '$p.name', category: '$p.category', reviews: 1, avg_rating: { $round: ['$avg_rating', 2] } } },
  { $sort: { avg_rating: -1, reviews: -1, _id: 1 } }, { $limit: 5 }
]).forEach(printjson);

hdr('L5. Products never ordered (anti-join with $lookup on the multikey index)');
d.products.aggregate([
  { $lookup: { from: 'orders', localField: '_id', foreignField: 'items.product_id', as: 'o', pipeline: [{ $limit: 1 }, { $project: { _id: 1 } }] } },
  { $match: { o: { $size: 0 } } },
  { $project: { name: 1, category: 1 } }
]).forEach(printjson);
print('(empty list above means every product has at least one order)');

hdr('L6. Orders by status: count, revenue and share of all orders');
d.orders.aggregate([
  { $group: { _id: '$status', orders: { $sum: 1 }, total_inr: { $sum: '$total_amount_inr' } } },
  { $setWindowFields: { output: { all_orders: { $sum: '$orders', window: { documents: ['unbounded', 'unbounded'] } } } } },
  { $project: { orders: 1, total_inr: { $round: ['$total_inr', 2] }, share_pct: { $round: [{ $multiply: [{ $divide: ['$orders', '$all_orders'] }, 100] }, 1] } } },
  { $sort: { orders: -1 } }
]).forEach(printjson);
