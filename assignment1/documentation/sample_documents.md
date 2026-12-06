# Sample Documents (first/representative documents from `data/cleaned/*.ndjson`, MongoDB Extended JSON)

## customers

```json
{
  "_id": "C0001",
  "full_name": "Rahul Bose",
  "email": "rahul.bose1@example.com",
  "tier": "Regular",
  "signup_date": {
    "$date": "2025-06-19T00:00:00Z"
  },
  "addresses": [
    {
      "label": "Home",
      "line1": "210 Market Road",
      "city": "Kolkata",
      "state": "West Bengal",
      "pincode": "700655",
      "is_default": true
    }
  ]
}
```

## products

```json
{
  "_id": "P0001",
  "sku": "SKU-0001",
  "name": "Voltra Earbuds",
  "category": "Electronics",
  "brand": "Voltra",
  "price_inr": 3299.0,
  "stock_units": 307,
  "listed_on": {
    "$date": "2024-11-17T00:00:00Z"
  },
  "is_active": true,
  "specs": {
    "warranty_months": 6,
    "colour": "Red"
  }
}
```

## orders

```json
{
  "_id": "O000001",
  "customer_id": "C0021",
  "order_date": {
    "$date": "2025-02-03T00:00:00Z"
  },
  "status": "Delivered",
  "payment": {
    "method": "Credit Card",
    "status": "Paid"
  },
  "shipping": {
    "city": "Mumbai",
    "state": "Maharashtra",
    "pincode": "400643",
    "fee_inr": 0.0
  },
  "items": [
    {
      "line_no": 1,
      "product_id": "P0050",
      "quantity": 1,
      "unit_price_inr": 1699.0,
      "discount_pct": 0,
      "line_total_inr": 1699.0
    },
    {
      "line_no": 2,
      "product_id": "P0031",
      "quantity": 1,
      "unit_price_inr": 3949.0,
      "discount_pct": 0,
      "line_total_inr": 3949.0
    },
    {
      "line_no": 3,
      "product_id": "P0020",
      "quantity": 1,
      "unit_price_inr": 1199.0,
      "discount_pct": 0,
      "line_total_inr": 1199.0
    }
  ],
  "subtotal_inr": 6847.0,
  "total_amount_inr": 6847.0,
  "delivered_date": {
    "$date": "2025-02-08T00:00:00Z"
  }
}
```

## reviews

```json
{
  "_id": "R00001",
  "product_id": "P0004",
  "customer_id": "C0126",
  "order_id": "O000004",
  "rating": 5,
  "review_text": "Exactly as described. Very happy.",
  "review_date": {
    "$date": "2025-03-22T00:00:00Z"
  }
}
```
