# How to Run Leutik.com Microservices

This project consists of multiple microservices. You can run each one independently using Uvicorn.

## Service Ports:
- **Auth Service**: `http://localhost:8001`
- **Event Service**: `http://localhost:8002`
- **Order Service**: `http://localhost:8003`
- **Ticketing Service**: `http://localhost:8004`
- **Scanning Service**: `http://localhost:8005`
- **Fraud Service**: `http://localhost:8006`

## Step-by-Step Instructions:

### 1. Install Dependencies
Run from the root directory:
```bash
pip install -r requirements.txt
```

### 2. Setup Database
Run the setup script to create tables and enums:
```bash
python -m services.setup_db
```

### 3. Run Services
Open separate terminals for each service:

**Auth Service:**
```bash
python -m services.auth.main
```

**Event Service:**
```bash
python -m services.event.main
```

**Order Service:**
```bash
python -m services.order.main
```

**Ticketing Service:**
```bash
python -m services.ticketing.main
```

**Scanning Service:**
```bash
python -m services.scanning.main
```

**Fraud Service:**
```bash
python -m services.fraud.main
```

## Testing the Flow:
1. **Register/Login** via Auth Service to get a JWT.
2. **Create an Event** via Event Service.
3. **Purchase a Ticket** via Order Service.
4. **Generate & Download PDF** via Ticketing Service.
5. **Scan & Validate** via Scanning Service.
