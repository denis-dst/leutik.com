from fastapi import FastAPI, Depends, HTTPException, Query, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Order, Ticket, TicketCategory, Event, Wristband
from .ticket_generator import create_tickets_pdf # Import re-usable logic
import uuid
import os
import datetime

app = FastAPI(title="Leutik Ticketing & QR Generation Service")

@app.get("/")
def health_check():
    return {"status": "ok", "service": "Ticketing Service"}

# This is a mock function to simulate background task 
# In real-world, we'd use a message queue like RabbitMQ or Celery
@app.post("/generate-tickets/{order_id}")
def generate_order_tickets(order_id: uuid.UUID, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id, Order.status == "paid").first()
    if not order:
        raise HTTPException(status_code=404, detail="Paid order not found")
    
    # Check if already generated
    existing_tickets = db.query(Ticket).filter(Ticket.order_id == order_id).all()
    if existing_tickets:
        return {"tickets": [str(t.id) for t in existing_tickets], "message": "Tickets already generated"}
    
    # We'll assume the order is for categorical tickets (simplified)
    # This logic creates one ticket record and the PDF file
    
    # For now, let's just use the first category in the order (assuming 1 category for this mock)
    # In a real app, this would be more complex and linked to order items.
    
    # Sample Mock data for the generator
    u_str = str(uuid.uuid4())
    serial = f"LEU-{u_str[:8].upper()}"
    qr_data = f"TICKET-{serial}-{order_id}"
    
    new_ticket = Ticket(
        order_id=order_id,
        category_id=None, # Simplified for mock
        serial_number=serial,
        qr_code_data=qr_data,
        status="active"
    )
    db.add(new_ticket)
    db.commit()
    
    # PDF generation in background (or synchronous for now)
    pdf_path = f"tickets_{order_id}.pdf"
    event_name = "Leutik Event 2026"
    category_name = "Standard"
    
    tickets_data = [
        {"serial": serial, "category": category_name, "qr_data": qr_data}
    ]
    
    create_tickets_pdf(pdf_path, event_name, tickets_data)
    
    return {"ticket_id": str(new_ticket.id), "pdf_download": f"/download/{order_id}"}

@app.post("/redeem")
def redeem_ticket(ticket_code: str, db: Session = Depends(get_db)):
    # 1. Find ticket
    ticket = db.query(Ticket).filter(Ticket.serial_number == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if ticket.status == "redeemed":
        raise HTTPException(status_code=400, detail="Ticket already redeemed")
    
    # 2. Create wristband
    u_str = str(uuid.uuid4())
    new_wristband = Wristband(
        ticket_id=ticket.id,
        rfid_tag_id=f"RFID-{u_str[:8].upper()}",
        is_active=True
    )
    db.add(new_wristband)
    
    # 3. Update ticket status
    ticket.status = "redeemed"
    db.commit()
    db.refresh(new_wristband)
    
    return {
        "wristband_id": str(new_wristband.id),
        "rfid_tag_id": new_wristband.rfid_tag_id,
        "message": "Ticket redeemed successfully"
    }

@app.get("/tickets/{ticket_code}")
def get_ticket(ticket_code: str, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.serial_number == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {
        "id": str(ticket.id),
        "serial": ticket.serial_number,
        "status": ticket.status,
        "generated_at": ticket.generated_at
    }

@app.get("/order-tickets/{order_id}")
def get_order_tickets(order_id: uuid.UUID, db: Session = Depends(get_db)):
    tickets = db.query(Ticket).filter(Ticket.order_id == order_id).all()
    if not tickets:
        raise HTTPException(status_code=404, detail="No tickets found for this order")
    
    results = []
    for t in tickets:
        cat = db.query(TicketCategory).filter(TicketCategory.id == t.category_id).first()
        event = db.query(Event).filter(Event.id == cat.event_id).first()
        results.append({
            "id": str(t.id),
            "serial": t.serial_number,
            "qr": t.qr_code_data,
            "status": t.status,
            "event_name": event.name,
            "category_name": cat.name,
            "location": event.location,
            "date": event.start_time
        })
    return results

@app.get("/download/{order_id}")
def download_ticket(order_id: uuid.UUID):
    pdf_path = f"tickets_{order_id}.pdf"
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(pdf_path, media_type="application/pdf", filename=pdf_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
