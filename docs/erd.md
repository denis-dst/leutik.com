# Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    EVENTS ||--o{ TICKET_CATEGORIES : has
    TICKET_CATEGORIES ||--o{ TICKETS : generates
    ORDERS ||--o{ TICKETS : contains
    ORDERS ||--o{ PAYMENTS : has
    TICKETS ||--o| WRISTBANDS : redeemed_as
    WRISTBANDS ||--o{ SCAN_LOGS : tracked_by
    SCAN_LOGS ||--o{ FRAUD_ALERTS : triggers

    USERS {
        uuid id PK
        string name
        string email
        string password_hash
        string role "admin, staff, buyer"
        timestamp created_at
    }

    EVENTS {
        uuid id PK
        string name
        text description
        timestamp start_time
        timestamp end_time
        string location
        string status "draft, published, cancelled"
    }

    TICKET_CATEGORIES {
        uuid id PK
        uuid event_id FK
        string name
        decimal price
        integer quota
        integer sold_count
    }

    ORDERS {
        uuid id PK
        uuid user_id FK
        decimal total_amount
        string status "pending, paid, cancelled, expired"
        timestamp created_at
    }

    PAYMENTS {
        uuid id PK
        uuid order_id FK
        string method
        string transaction_id
        decimal amount
        string status "pending, success, failed"
        timestamp created_at
    }

    TICKETS {
        uuid id PK
        uuid order_id FK
        uuid category_id FK
        string serial_number "Unique 128-bit"
        string qr_code_data
        string status "active, redeemed, cancelled"
        timestamp generated_at
    }

    WRISTBANDS {
        uuid id PK
        uuid ticket_id FK
        string rfid_tag_id
        string status "active, deactived"
        timestamp assigned_at
    }

    SCAN_LOGS {
        uuid id PK
        uuid wristband_id FK
        string gate_id
        string direction "in, out"
        boolean is_valid
        timestamp scanned_at
    }

    FRAUD_ALERTS {
        uuid id PK
        uuid log_id FK
        string reason
        string severity "low, medium, high"
        timestamp detected_at
    }
```
