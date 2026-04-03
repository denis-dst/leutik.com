import requests
import json
import time

AUTH_URL = "http://localhost:8001"
EVENT_URL = "http://localhost:8002"
ORDER_URL = "http://localhost:8003"
TICKET_URL = "http://localhost:8004"
SCAN_URL = "http://localhost:8005"
FRAUD_URL = "http://localhost:8006"

def print_result(case_id, service, endpoint, input_data, expected, actual, status):
    print(f"CASE ID: {case_id}")
    print(f"Service: {service}")
    print(f"Endpoint: {endpoint}")
    print(f"Input: {json.dumps(input_data)}")
    print(f"Expected: {expected}")
    print(f"Actual: {actual}")
    print(f"Status: {status}")
    print("-" * 50)

def safe_json(resp):
    try:
        return resp.json()
    except:
        return {"error": "Not a JSON response", "text": resp.text}

def run_tests():
    test_user = {
        "name": "QA Tester",
        "email": f"tester_{int(time.time())}@example.com",
        "password": "strongpassword123"
    }
    
    # 1. AUTH SERVICE TESTING
    # Register
    case_1_input = test_user
    resp_1 = requests.post(f"{AUTH_URL}/register", json=case_1_input)
    json_1 = safe_json(resp_1)
    status_1 = "PASS" if resp_1.status_code == 200 else "FAIL"
    token = json_1.get("access_token")
    print_result("AUTH-01", "Auth Service", "/register", case_1_input, "200 & JWT Token", f"{resp_1.status_code} {json_1}", status_1)

    # Login
    case_2_input = {"email": test_user["email"], "password": test_user["password"]}
    resp_2 = requests.post(f"{AUTH_URL}/login", json=case_2_input)
    json_2 = safe_json(resp_2)
    status_2 = "PASS" if resp_2.status_code == 200 and "access_token" in json_2 else "FAIL"
    print_result("AUTH-02", "Auth Service", "/login", case_2_input, "200 & JWT Token", f"{resp_2.status_code} {json_2}", status_2)

    # Invalid Login
    case_3_input = {"email": test_user["email"], "password": "wrongpassword"}
    resp_3 = requests.post(f"{AUTH_URL}/login", json=case_3_input)
    json_3 = safe_json(resp_3)
    status_3 = "PASS" if resp_3.status_code == 401 else "FAIL"
    print_result("AUTH-03", "Auth Service", "/login", case_3_input, "401 Unauthorized", f"{resp_3.status_code} {json_3}", status_3)

    # Get User ID for further tests
    from jose import jwt
    decoded_token = jwt.get_unverified_claims(token)
    user_id = decoded_token.get("sub")

    # 2. EVENT SERVICE TESTING
    # Create Event
    case_4_input = {
        "name": "Enterprise QA Summit 2026",
        "description": "Annual conference for QA Professionals",
        "start_time": "2026-10-10T09:00:00",
        "end_time": "2026-10-10T17:00:00",
        "location": "Jakarta Convention Center",
        "categories": [
            {"name": "VIP", "price": 1500000.0, "quota": 100},
            {"name": "Regular", "price": 750000.0, "quota": 500}
        ]
    }
    resp_4 = requests.post(f"{EVENT_URL}/events", json=case_4_input)
    json_4 = safe_json(resp_4)
    event_id = json_4.get("id")
    status_4 = "PASS" if resp_4.status_code == 200 else "FAIL"
    print_result("EV-01", "Event Service", "/events", case_4_input, "200 & Event ID", f"{resp_4.status_code} {json_4}", status_4)

    # List Events
    resp_5 = requests.get(f"{EVENT_URL}/events")
    json_5 = safe_json(resp_5)
    status_5 = "PASS" if resp_5.status_code == 200 and len(json_5) > 0 else "FAIL"
    print_result("EV-02", "Event Service", "/events", {}, "200 & List", f"{resp_5.status_code} Items count: {len(json_5 if resp_5.status_code==200 else [])}", status_5)

    # Get Category ID
    category_id = json_5[0]["categories"][0]["id"]

    # 3. ORDER SERVICE TESTING
    # Purchase Ticket
    case_6_input = {
        "user_id": user_id,
        "category_id": category_id,
        "quantity": 1
    }
    resp_6 = requests.post(f"{ORDER_URL}/purchase", json=case_6_input)
    json_6 = safe_json(resp_6)
    order_id = json_6.get("order_id")
    status_6 = "PASS" if resp_6.status_code == 200 else "FAIL"
    print_result("ORD-01", "Order Service", "/purchase", case_6_input, "200 & Order Paid", f"{resp_6.status_code} {json_6}", status_6)

    # 4. TICKETING SERVICE TESTING
    # Generate Ticket
    resp_7 = requests.post(f"{TICKET_URL}/generate-tickets/{order_id}")
    json_7 = safe_json(resp_7)
    ticket_id = json_7.get("ticket_id")
    status_7 = "PASS" if resp_7.status_code == 200 else "FAIL"
    print_result("TIK-01", "Ticketing Service", f"/generate-tickets/{order_id}", {}, "200 & Ticket ID", f"{resp_7.status_code} {json_7}", status_7)

    # Get Ticket Code
    # I need to get the serial number
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    import os
    from dotenv import load_dotenv
    load_dotenv()
    engine = create_engine(f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}")
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    from services.models import Ticket as TicketModel
    ticket_rec = db.query(TicketModel).filter(TicketModel.id == ticket_id).first()
    ticket_code = ticket_rec.serial_number
    db.close()

    # Redeem Ticket
    case_8_input = {"ticket_code": ticket_code}
    resp_8 = requests.post(f"{TICKET_URL}/redeem", params={"ticket_code": ticket_code})
    json_8 = safe_json(resp_8)
    wristband_id = json_8.get("wristband_id")
    status_8 = "PASS" if resp_8.status_code == 200 else "FAIL"
    print_result("TIK-02", "Ticketing Service", "/redeem", case_8_input, "200 & Wristband ID", f"{resp_8.status_code} {json_8}", status_8)

    # 5. SCANNING SERVICE TESTING
    # Check-in Scan
    case_9_input = {
        "serial_number": ticket_code,
        "gate_id": "GATE-01",
        "direction": "in"
    }
    resp_9 = requests.post(f"{SCAN_URL}/scan", json=case_9_input)
    json_9 = safe_json(resp_9)
    status_9 = "PASS" if resp_9.status_code == 200 else "FAIL"
    print_result("SCAN-01", "Scanning Service", "/scan", case_9_input, "200 & Access Granted", f"{resp_9.status_code} {json_9}", status_9)

    # Duplicate Scan (should fail)
    resp_10 = requests.post(f"{SCAN_URL}/scan", json=case_9_input)
    json_10 = safe_json(resp_10)
    status_10 = "PASS" if resp_10.status_code == 400 else "FAIL"
    print_result("SCAN-02", "Scanning Service", "/scan", case_9_input, "400 & Already Scanned IN", f"{resp_10.status_code} {json_10}", status_10)

    # Checkout Scan
    case_11_input = {
        "serial_number": ticket_code,
        "gate_id": "GATE-01",
        "direction": "out"
    }
    resp_11 = requests.post(f"{SCAN_URL}/scan", json=case_11_input)
    json_11 = safe_json(resp_11)
    status_11 = "PASS" if resp_11.status_code == 200 else "FAIL"
    print_result("SCAN-03", "Scanning Service", "/scan", case_11_input, "200 & Access Granted", f"{resp_11.status_code} {json_11}", status_11)

    # 6. FRAUD SERVICE TESTING
    # Check Fraud
    resp_12 = requests.post(f"{FRAUD_URL}/fraud/check/{wristband_id}")
    json_12 = safe_json(resp_12)
    status_12 = "PASS" if resp_12.status_code == 200 else "FAIL"
    print_result("FRAUD-01", "Fraud Service", f"/fraud/check/{wristband_id}", {}, "200 & Fraud Result", f"{resp_12.status_code} {json_12}", status_12)

if __name__ == "__main__":
    try:
        run_tests()
    except Exception as e:
        print(f"Error running tests: {e}")
