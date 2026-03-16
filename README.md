# E-Commerce Backend API — MongoDB + MongoEngine ORM

Django REST Framework backend using **MongoEngine** as the ORM layer over MongoDB.  
No djongo, no raw pymongo — clean `Document`, `ReferenceField`, and `EmbeddedDocument` ORM models throughout.

---

## Tech Stack

| Layer       | Technology                     |
|-------------|--------------------------------|
| Language    | Python 3.10+                   |
| Framework   | Django 4.2                     |
| API Layer   | Django REST Framework 3.15     |
| ORM         | MongoEngine 0.27               |
| Database    | MongoDB 6+ (local or Atlas)    |
| Driver      | PyMongo 4.6                    |

---

## Project Structure

```
ecommerce_mongo/
├── manage.py
├── requirements.txt
├── .env                        ← MongoDB URI goes here
├── ecommerce/
│   ├── __init__.py             ← mongoengine.connect() called here
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── products/
│   ├── models.py               ← Product(me.Document)
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
├── cart/
│   ├── models.py               ← CartItem(me.Document) + ReferenceField(Product)
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
└── orders/
    ├── models.py               ← Order(me.Document) + EmbeddedDocumentListField(OrderItem)
    ├── serializers.py
    ├── views.py
    └── urls.py
```

---

## MongoDB Collections

| Collection   | MongoEngine Model | Notes                              |
|--------------|-------------------|------------------------------------|
| `products`   | `Product`         | Product catalogue                  |
| `cart_items` | `CartItem`        | Per-user cart, FK → Product        |
| `orders`     | `Order`           | Order + items embedded in one doc  |

> `OrderItem` is an **EmbeddedDocument** — stored inside the Order document itself.  
> No separate collection, no JOINs needed.

---

## Setup & Run

### 1. Create virtual environment & install

```bash
python -m venv venv
source venv/bin/activate          # Linux/Mac
venv\Scripts\activate             # Windows

pip install -r requirements.txt
```

### 2. Configure MongoDB

Edit `.env`:

```env
# Local MongoDB
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=ecommerce_db

# OR — MongoDB Atlas
MONGO_URI=mongodb+srv://<user>:<password>@cluster0.xxxxx.mongodb.net
MONGO_DB_NAME=ecommerce_db
```

### 3. Start MongoDB locally (if not using Atlas)

```bash
# macOS (Homebrew)
brew services start mongodb-community

# Ubuntu
sudo systemctl start mongod

# Windows — start MongoDB service from Services panel
```

### 4. Run the server

```bash
python manage.py runserver
```

> No `makemigrations` or `migrate` needed.  
> MongoEngine creates collections automatically on first document insert.

API live at: **http://127.0.0.1:8000/**

---

## API Reference

### Products `/api/products/`

| Method | Endpoint               | Description              |
|--------|------------------------|--------------------------|
| GET    | `/api/products/`       | List all products        |
| POST   | `/api/products/`       | Add a new product        |
| GET    | `/api/products/<id>/`  | Get product by ID        |
| PUT    | `/api/products/<id>/`  | Full update              |
| PATCH  | `/api/products/<id>/`  | Partial update           |
| DELETE | `/api/products/<id>/`  | Delete product           |

**Query params:** `?search=laptop` · `?category=electronics` · `?ordering=-price`

**Valid categories:** `electronics` · `clothing` · `books` · `home` · `sports` · `other`

#### Add Product
```json
POST /api/products/
{
  "name": "Wireless Headphones",
  "description": "Noise-cancelling over-ear headphones",
  "price": "2999.00",
  "stock_quantity": 50,
  "category": "electronics"
}
```

#### Response
```json
{
  "message": "Product created successfully.",
  "data": {
    "id": "665f1a2b3c4d5e6f7a8b9c0d",
    "name": "Wireless Headphones",
    "price": "2999.00",
    "stock_quantity": 50,
    "category": "electronics",
    "created_at": "2024-06-04T10:30:00+00:00",
    "updated_at": "2024-06-04T10:30:00+00:00"
  }
}
```

---

### Cart `/api/cart/`

| Method | Endpoint             | Description              |
|--------|----------------------|--------------------------|
| GET    | `/api/cart/?user_id=u1` | View cart for user    |
| POST   | `/api/cart/`         | Add product to cart      |
| PATCH  | `/api/cart/<id>/`    | Update item quantity     |
| DELETE | `/api/cart/<id>/`    | Remove item from cart    |

#### Add to Cart
```json
POST /api/cart/
{
  "user_id": "user123",
  "product": "665f1a2b3c4d5e6f7a8b9c0d",
  "quantity": 2
}
```

#### View Cart Response
```json
{
  "user_id": "user123",
  "items": [
    {
      "id": "665f1b3c4d5e6f7a8b9c0e1f",
      "user_id": "user123",
      "product": "665f1a2b3c4d5e6f7a8b9c0d",
      "product_detail": { "id": "665f1a2b...", "name": "Wireless Headphones", "price": "2999.00", ... },
      "quantity": 2,
      "subtotal": "5998.00",
      "added_at": "2024-06-04T10:35:00+00:00"
    }
  ],
  "total_items": 1,
  "grand_total": "5998.00"
}
```

---

### Orders `/api/orders/`

| Method | Endpoint                    | Description              |
|--------|-----------------------------|--------------------------|
| POST   | `/api/orders/place/`        | Place order from cart    |
| GET    | `/api/orders/?user_id=u1`   | Order history            |
| GET    | `/api/orders/<id>/`         | Single order detail      |
| PATCH  | `/api/orders/<id>/status/`  | Update order status      |

**Status filter:** `?user_id=user123&status=pending`

#### Place Order
```json
POST /api/orders/place/
{
  "user_id": "user123"
}
```

#### Place Order Response
```json
{
  "message": "Order placed successfully.",
  "data": {
    "id": "665f1c4d5e6f7a8b9c0f1a2b",
    "user_id": "user123",
    "total_amount": "5998.00",
    "status": "pending",
    "items": [
      {
        "product": "665f1a2b3c4d5e6f7a8b9c0d",
        "product_name": "Wireless Headphones",
        "product_price": "2999.00",
        "quantity": 2,
        "subtotal": "5998.00"
      }
    ],
    "created_at": "2024-06-04T10:40:00+00:00",
    "updated_at": "2024-06-04T10:40:00+00:00"
  }
}
```

#### Update Order Status
```json
PATCH /api/orders/<id>/status/
{
  "status": "completed"
}
```

---

## Business Logic

| Rule | Detail |
|------|--------|
| Stock check on cart add | Blocked if stock < requested quantity |
| Pre-flight order validation | All items checked before any stock is decremented |
| Price snapshot | `product_price` stored in OrderItem at purchase time |
| Stock restore on cancel | Cancelling an order re-increments stock via ORM save |
| Cart cleared on order | `CartItem.objects.filter(user_id=...).delete()` after order |
| Duplicate cart guard | Adding already-carted product increments qty, no duplicate |

### Out-of-stock error
```json
{
  "error": "Some items are out of stock.",
  "details": [
    "'Wireless Headphones': requested 10, only 3 in stock."
  ]
}
```

---

## Postman Collection

Import in Postman via **Import → Raw JSON**:

```json
{
  "info": { "name": "E-Commerce API (MongoEngine)", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json" },
  "item": [
    {
      "name": "Products",
      "item": [
        { "name": "Add Product",    "request": { "method": "POST",   "header": [{"key":"Content-Type","value":"application/json"}], "url": "http://127.0.0.1:8000/api/products/",       "body": { "mode": "raw", "raw": "{\"name\":\"Wireless Headphones\",\"description\":\"Noise-cancelling\",\"price\":\"2999.00\",\"stock_quantity\":50,\"category\":\"electronics\"}" }}},
        { "name": "List Products",  "request": { "method": "GET",    "url": "http://127.0.0.1:8000/api/products/" }},
        { "name": "Filter Category","request": { "method": "GET",    "url": "http://127.0.0.1:8000/api/products/?category=electronics" }},
        { "name": "Search",         "request": { "method": "GET",    "url": "http://127.0.0.1:8000/api/products/?search=headphone" }},
        { "name": "Get Product",    "request": { "method": "GET",    "url": "http://127.0.0.1:8000/api/products/<product_id>/" }},
        { "name": "Update Product", "request": { "method": "PATCH",  "header": [{"key":"Content-Type","value":"application/json"}], "url": "http://127.0.0.1:8000/api/products/<product_id>/", "body": { "mode": "raw", "raw": "{\"price\":\"2499.00\",\"stock_quantity\":45}" }}},
        { "name": "Delete Product", "request": { "method": "DELETE", "url": "http://127.0.0.1:8000/api/products/<product_id>/" }}
      ]
    },
    {
      "name": "Cart",
      "item": [
        { "name": "Add to Cart",      "request": { "method": "POST",   "header": [{"key":"Content-Type","value":"application/json"}], "url": "http://127.0.0.1:8000/api/cart/",         "body": { "mode": "raw", "raw": "{\"user_id\":\"user123\",\"product\":\"<product_id>\",\"quantity\":2}" }}},
        { "name": "View Cart",        "request": { "method": "GET",    "url": "http://127.0.0.1:8000/api/cart/?user_id=user123" }},
        { "name": "Update Cart Item", "request": { "method": "PATCH",  "header": [{"key":"Content-Type","value":"application/json"}], "url": "http://127.0.0.1:8000/api/cart/<cart_item_id>/", "body": { "mode": "raw", "raw": "{\"quantity\":5}" }}},
        { "name": "Remove Item",      "request": { "method": "DELETE", "url": "http://127.0.0.1:8000/api/cart/<cart_item_id>/" }}
      ]
    },
    {
      "name": "Orders",
      "item": [
        { "name": "Place Order",         "request": { "method": "POST",  "header": [{"key":"Content-Type","value":"application/json"}], "url": "http://127.0.0.1:8000/api/orders/place/",           "body": { "mode": "raw", "raw": "{\"user_id\":\"user123\"}" }}},
        { "name": "Order History",       "request": { "method": "GET",   "url": "http://127.0.0.1:8000/api/orders/?user_id=user123" }},
        { "name": "Filter by Status",    "request": { "method": "GET",   "url": "http://127.0.0.1:8000/api/orders/?user_id=user123&status=pending" }},
        { "name": "Get Order",           "request": { "method": "GET",   "url": "http://127.0.0.1:8000/api/orders/<order_id>/" }},
        { "name": "Update Status",       "request": { "method": "PATCH", "header": [{"key":"Content-Type","value":"application/json"}], "url": "http://127.0.0.1:8000/api/orders/<order_id>/status/", "body": { "mode": "raw", "raw": "{\"status\":\"completed\"}" }}}
      ]
    }
  ]
}
```

---

## Error Response Format

```json
{ "error": "Human-readable message." }
{ "error": "Some items are out of stock.", "details": ["..."] }
```

| Code | Meaning                       |
|------|-------------------------------|
| 200  | OK                            |
| 201  | Created                       |
| 400  | Validation / out of stock     |
| 404  | Document not found            |
