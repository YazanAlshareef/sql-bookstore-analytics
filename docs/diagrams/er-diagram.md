# Entity relationship diagram

Tables, keys and relationships in the bookstore schema.

```mermaid
erDiagram
    authors ||--o{ books : writes
    categories ||--o{ books : groups
    customers ||--o{ orders : places
    orders ||--o{ order_items : contains
    books ||--o{ order_items : "sold as"
    books ||--o{ inventory_movements : "stock moves"
    suppliers |o--o{ inventory_movements : supplies
    order_items |o--o{ inventory_movements : "sale or return"

    authors {
        int author_id PK
        text name UK
    }
    categories {
        int category_id PK
        text name UK
    }
    suppliers {
        int supplier_id PK
        text name UK
        text email UK
        text country
    }
    books {
        int book_id PK
        text isbn UK
        text title
        int author_id FK
        int category_id FK
        int list_price_cents
        int published_year
    }
    customers {
        int customer_id PK
        text first_name
        text last_name
        text email UK
        text city
        text joined_on
    }
    orders {
        int order_id PK
        int customer_id FK
        text ordered_on
        text channel
        text status
    }
    order_items {
        int order_id PK, FK
        int book_id PK, FK
        int quantity
        int unit_price_cents
    }
    inventory_movements {
        int movement_id PK
        int book_id FK
        text moved_on
        text movement_type
        int quantity_change
        int supplier_id FK
        int unit_cost_cents
        int order_id FK
    }
```

Caption: the 8 tables in `schema.sql`. `inventory_movements` also has a composite foreign key `(order_id, book_id)` to `order_items`, which is the "sale or return" link. `supplier_id` and `order_id` are nullable.

Source: [schema.sql](../../schema.sql)
