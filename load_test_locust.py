from locust import HttpUser, task, between
import uuid
import random

class TicketingUser(HttpUser):
    wait_time = between(1, 2.5) # Wait between 1 and 2.5 seconds between tasks
    
    auth_host = "http://localhost:8001"
    event_host = "http://localhost:8002"
    order_host = "http://localhost:8003"
    ticketing_host = "http://localhost:8004"
    scanning_host = "http://localhost:8005"
    
    def on_start(self):
        """ Register a random user on start of session """
        self.user_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
        # Since on_start is called per user session, we can register them now
        with self.client.post(f"{self.auth_host}/register", json={
            "name": "Load Test User",
            "email": self.user_email,
            "password": "password123"
        }, catch_response=True) as response:
             if response.status_code == 200:
                 self.access_token = response.json().get("access_token")
                 # Decode JWT or extract user_id if needed, but for now we'll mock it
                 self.user_id = str(uuid.uuid4())
             else:
                 response.failure(f"Registration failed: {response.status_code}")

    @task(3)
    def browse_events(self):
        """ Users browse events frequently (Weight 3) """
        res = self.client.get(f"{self.event_host}/events")
        if res.status_code == 200 and len(res.json()) > 0:
            self.events = res.json()

    @task(1)
    def purchase_and_scan(self):
        """ Users purchase and scan (Weight 1) """
        if hasattr(self, 'events') and len(self.events) > 0:
            event = random.choice(self.events)
            category = random.choice(event['categories'])
            
            # Purchase
            with self.client.post(f"{self.order_host}/purchase", json={
                "user_id": self.user_id,
                "category_id": category['id'],
                "quantity": 1
            }, catch_response=True) as res:
                if res.status_code == 200:
                    order_id = res.json().get("order_id")
                    
                    # Generate Ticket
                    with self.client.post(f"{self.ticketing_host}/generate-tickets/{order_id}", catch_response=True) as res_t:
                        if res_t.status_code == 200:
                            ticket_id = res_t.json().get("ticket_id")
                            # Simulate Scan (in/out)
                            # Assuming serial number is derived or we retrieve it
                            # For load testing we can just hit the SCAN endpoint
                            serial = f"LT-{order_id[:8]}"
                            self.client.post(f"{self.scanning_host}/scan", json={
                                "serial_number": serial,
                                "gate_id": "LOAD-GATE-1",
                                "direction": "in"
                            })
                            # Wait a bit then scan out
                            self.client.post(f"{self.scanning_host}/scan", json={
                                "serial_number": serial,
                                "gate_id": "LOAD-GATE-1",
                                "direction": "out"
                            })
