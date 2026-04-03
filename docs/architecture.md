# High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "External Layers"
        LB[Load Balancer]
        CDN[CDN - Static Assets]
    end

    subgraph "Service Layer"
        AG[API Gateway]
        AuthS[Auth Service]
        EventS[Event Management Service]
        OrderS[Order & Payment Service]
        TicketS[Ticketing & QR Gen Service]
        ScanS[Scanning & Validation Service]
        FraudS[Fraud Prevention Service]
    end

    subgraph "Data Layer"
        PG[(PostgreSQL - Primary)]
        Redis[(Redis - Cache/Queue)]
    end

    subgraph "Clients"
        Web[Web Browser]
        Mobile[Mobile App - Scanning]
        Admin[Admin Dashboard]
    end

    Web --> LB
    Mobile --> LB
    LB --> AG
    AG --> AuthS
    AG --> EventS
    AG --> OrderS
    AG --> TicketS
    AG --> ScanS
    OrderS --> PG
    OrderS --> Redis
    TicketS --> PG
    ScanS --> Redis
    ScanS --> PG
    FraudS --> PG
```

## Service Breakdown

1.  **Event Management Service**: Create/manage events, ticket categories, and inventory.
2.  **Order & Payment Service**: Handle checkout, payment gateway integration (Stripe/Midtrans), and status updates.
3.  **Ticketing Service**: Generate unique ticket IDs, QR/Barcodes, and PDF generation.
4.  **Scanning & Validation Service**: QR validation API, offline sync support, and real-time gate logs.
5.  **Fraud Prevention Service**: Monitor suspicious purchase patterns and scan anomalies.
6.  **Crowd Monitoring Dashboard**: Real-time analytics from scanning logs.
