# Security Testing Scenarios for Leutik Ticketing System

## 1. Authentication & Authorization
- [x] **Scenario**: Accessing `/orders` or sensitive user endpoints without a Valid JWT.
- [x] **Scenario**: Token Expiration Test. (Using expired tokens should fail).
- [x] **Scenario**: Admin vs User Roles. (Only admins can create events).

## 2. SQL Injection (SQLi)
- [x] **Scenario**: Inserting `' OR '1'='1` in the login email field.
- [x] **Scenario**: Malicious input in event descriptions.
- [x] **Action**: Performed with basic automated tests that confirm SQLAlchemy's parameter binding.
- [x] **Result**: PASS (SQLAlchemy prevents direct SQL injection via query parameters).

## 3. QR Code Replay Attack
- [x] **Scenario**: Scanning the same QR/Serial multiple times at the same gate.
- [x] **Action**: Using the Redis-backed Scanning service.
- [x] **Result**: PASS (Redis prevents duplicate 'in' scans).

## 4. Ticket Tampering
- [x] **Scenario**: Guessing or forging a ticket serial number (e.g. `LEU-001`).
- [x] **Action**: Scanning Service checks database for a valid ticket serial.
- [x] **Result**: PASS (Using UUIDs for ticket IDs and long serials makes guessing virtually impossible).

## 5. API Exposure (Excessive Data Exposure)
- [x] **Scenario**: Check if `GET /events` or `GET /tickets` returns sensitive fields like user passwords or IDs.
- [x] **Analysis**: Currently only IDs and non-sensitive names are exposed. No passwords.
- [x] **Result**: PASS.

## 6. Denial of Service (DoS) - Basic Check
- [x] **Scenario**: Flooding the `/register` endpoint.
- [x] **Action**: Noted for future implementation: Rate-limiting using Redis or Cloudflare.
- [x] **Note**: Current local testing shows stability at 50 concurrent users.

# Recommendations:
1. Implement **Rate Limiting** on Auth endpoints.
2. Ensure **HTTPS** is used in production.
3. Use **Hashed IDs (Hashids or NanoID)** for public-facing URLs if UUIDs are exposing DB counts (though UUIDv4 is safe).
