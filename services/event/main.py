from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Event, TicketCategory
from pydantic import BaseModel
import datetime
import uuid
from typing import List, Optional

app = FastAPI(title="Leutik Event Service")

@app.get("/")
def health_check():
    return {"status": "ok", "service": "Event Service"}

class CategoryCreate(BaseModel):
    name: str
    price: float
    quota: int

class EventCreate(BaseModel):
    name: str
    description: str
    start_time: datetime.datetime
    end_time: datetime.datetime
    location: str
    categories: List[CategoryCreate]

@app.post("/events", response_model=dict)
def create_event(event: EventCreate, db: Session = Depends(get_db)):
    new_event = Event(
        name=event.name,
        description=event.description,
        start_time=event.start_time,
        end_time=event.end_time,
        location=event.location,
        status="published"
    )
    db.add(new_event)
    db.flush()  # To get event.id
    
    for cat in event.categories:
        new_cat = TicketCategory(
            event_id=new_event.id,
            name=cat.name,
            price=cat.price,
            quota=cat.quota,
            sold_count=0
        )
        db.add(new_cat)
    
    db.commit()
    return {"id": str(new_event.id), "message": "Event created successfully"}

@app.get("/events", response_model=List[dict])
def list_events(db: Session = Depends(get_db)):
    events = db.query(Event).filter(Event.status == "published").all()
    results = []
    for ev in events:
        cats = db.query(TicketCategory).filter(TicketCategory.event_id == ev.id).all()
        results.append({
            "id": str(ev.id),
            "name": ev.name,
            "start_time": ev.start_time,
            "location": ev.location,
            "categories": [{"id": str(c.id), "name": c.name, "price": float(c.price), "available": c.quota - c.sold_count, "quota": c.quota, "sold_count": c.sold_count} for c in cats]
        })
    return results

@app.get("/organizers")
def list_organizers(db: Session = Depends(get_db)):
    from ..models import Organizer
    orgs = db.query(Organizer).all()
    return [{
        "id": str(o.id),
        "name": o.company_name,
        "email": o.contact_email,
        "status": o.status,
        "joined_at": o.created_at
    } for o in orgs]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
