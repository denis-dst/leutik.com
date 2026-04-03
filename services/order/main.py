from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Order, TicketCategory, Payment, User
from pydantic import BaseModel
import uuid
import datetime
from typing import List

app = FastAPI(title="Leutik Order & Payment Service")

@app.get("/")
def health_check():
    return {"status": "ok", "service": "Order Service"}

class PurchaseRequest(BaseModel):
    user_id: uuid.UUID
    category_id: uuid.UUID
    quantity: int

@app.post("/purchase")
def purchase(request: PurchaseRequest, db: Session = Depends(get_db)):
    cat = db.query(TicketCategory).filter(TicketCategory.id == request.category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    
    # Check quota
    if cat.sold_count + request.quantity > cat.quota:
        raise HTTPException(status_code=400, detail="Quota exceeded")
    
    total_amount = cat.price * request.quantity
    
    # Create pending order
    new_order = Order(
        user_id=request.user_id,
        total_amount=total_amount,
        status="pending"
    )
    db.add(new_order)
    db.flush()
    
    # Simulate payment success (in real-world, this would hit a payment gateway)
    new_payment = Payment(
        order_id=new_order.id,
        method="credit_card",
        transaction_id=str(uuid.uuid4()),
        amount=total_amount,
        status="success"
    )
    db.add(new_payment)
    
    # Update order and sold count
    new_order.status = "paid"
    cat.sold_count += request.quantity
    
    db.commit()
    
    return {"order_id": str(new_order.id), "status": "paid", "message": "Purchase successful"}

@app.get("/my-tickets/{user_id}")
def list_user_tickets(user_id: uuid.UUID, db: Session = Depends(get_db)):
    from ..models import Ticket, Event
    orders = db.query(Order).filter(Order.user_id == user_id, Order.status == "paid").all()
    results = []
    for order in orders:
        tickets = db.query(Ticket).filter(Ticket.order_id == order.id).all()
        for t in tickets:
            cat = db.query(TicketCategory).filter(TicketCategory.id == t.category_id).first()
            event = db.query(Event).filter(Event.id == cat.event_id).first()
            results.append({
                "ticket_id": str(t.id),
                "event_name": event.name,
                "category": cat.name,
                "serial": t.serial_number,
                "status": t.status,
                "location": event.location,
                "date": event.start_time
            })
@app.get("/orders")
def list_orders(db: Session = Depends(get_db)):
    from sqlalchemy.orm import joinedload
    orders = db.query(Order).options(joinedload(Order.user)).order_by(Order.created_at.desc()).limit(100).all()
    return [{
        "id": str(o.id),
        "user_name": o.user.full_name if o.user else "Unknown",
        "amount": o.total_amount,
        "status": o.status,
        "created_at": o.created_at
    } for o in orders]

@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    from sqlalchemy import func
    total_rev = db.query(func.sum(Order.total_amount)).filter(Order.status == "paid").scalar() or 0
    tickets_sold = db.query(func.count(Order.id)).filter(Order.status == "paid").scalar() or 0
    
    # Category sales distribution
    cats = db.query(TicketCategory.name, TicketCategory.sold_count).all()
    distribution = [{"label": c[0], "value": c[1]} for c in cats]
    
    return {
        "revenue": total_rev,
        "tickets_sold": tickets_sold,
        "distribution": distribution
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
