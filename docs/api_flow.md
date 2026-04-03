# API Flows

## 1. Purchase Flow
- **User Selection**: User selects tickets → Event Service checks quota.
- **Order Creation**: Order Service creates pending order (Redis lock on inventory).
- **Payment**: User pays via Payment Gateway → Webhook notifies Order Service.
- **Confirmation**: Order Service marks as "Paid" → Ticketing Service triggers QR generation.

## 2. Scanning Flow (Check-in/Check-out)
- **Scanning**: Mobile scanner reads QR/Barcode.
- **Validation**: Scan Service validates against Redis (Check for "Already Scanned").
- **Logging**: Log success/fail in `scan_logs`.
- **Sync**: Async sync from Redis to PostgreSQL for real-time reporting.

## 3. Security Considerations
- **JWT**: Service-to-service auth.
- **Rate Limiting**: Prevent brute-force ticket checks.
- **Signed QR**: Prevent QR tampering.
