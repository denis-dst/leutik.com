import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
    stages: [
        { duration: '1m', target: 50 }, // simulate ramp up of traffic from 1 to 50 users over 1 minute.
        { duration: '3m', target: 50 }, // stay at 50 users for 3 minutes
        { duration: '1m', target: 0 },  // ramp-down to 0 users
    ],
};

const BASE_URL_AUTH = 'http://localhost:8001';
const BASE_URL_EVENT = 'http://localhost:8002';
const BASE_URL_ORDER = 'http://localhost:8003';
const BASE_URL_TICKET = 'http://localhost:8004';
const BASE_URL_SCAN = 'http://localhost:8005';

export default function () {
    // 1. Browse Events
    let resEvents = http.get(`${BASE_URL_EVENT}/events`);
    check(resEvents, { 'status is 200': (r) => r.status === 200 });
    
    if (resEvents.status === 200 && resEvents.json().length > 0) {
        let event = resEvents.json()[0];
        let categoryId = event.categories[0].id;

        // 2. Simulate Purchase (100 per minute as per request)
        // We'll use a random user ID for simulation
        let purchasePayload = JSON.stringify({
            user_id: '00000000-0000-0000-0000-000000000000', // Mock UUID
            category_id: categoryId,
            quantity: 1
        });
        let params = { headers: { 'Content-Type': 'application/json' } };
        let resOrder = http.post(`${BASE_URL_ORDER}/purchase`, purchasePayload, params);
        check(resOrder, { 'order successful': (r) => r.status === 200 });

        if (resOrder.status === 200) {
            let orderId = resOrder.json().order_id;
            
            // 3. Generate Ticket
            let resTicket = http.post(`${BASE_URL_TICKET}/generate-tickets/${orderId}`);
            check(resTicket, { 'ticket generated': (r) => r.status === 200 });
        }
    }

    sleep(1);
}
