from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Ticket, ScanLog, Wristband
from pydantic import BaseModel
import uuid
import datetime
import redis
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Leutik Gate Scanning & Validation Service")

@app.get("/")
def health_check():
    return {"status": "ok", "service": "Scanning Service"}

r = redis.Redis(host=os.getenv("REDIS_HOST", "localhost"), port=int(os.getenv("REDIS_PORT", 6379)), db=0)

class ScanRequest(BaseModel):
    serial_number: str
    gate_id: str
    direction: str # "in" or "out"

@app.post("/scan")
def scan_gate(request: ScanRequest, db: Session = Depends(get_db)):
    # 1. Basic validation (is it a valid ticket serial?)
    ticket = db.query(Ticket).filter(Ticket.serial_number == request.serial_number).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Invalid ticket serial")
    
    # 2. Redis: Check for "Already Scanned In" to prevent reuse of physical wristbands/tickets
    redis_key = f"scan_in:{request.serial_number}"
    is_in = r.get(redis_key)
    
    if request.direction == "in" and is_in:
        # Log as fraud or warning (tried twice)
        log = ScanLog(
            gate_id=request.gate_id,
            direction="in",
            is_valid=False,
            error_message="Duplicate 'in' scan detected (fraud/error)"
        )
        db.add(log)
        db.commit()
        raise HTTPException(status_code=400, detail="Ticket already scanned IN")
    
    if request.direction == "out" and not is_in:
        raise HTTPException(status_code=400, detail="Ticket not scanned IN, cannot scan OUT")
    
    # 3. Process Success
    if request.direction == "in":
        r.set(redis_key, "1")
    else:
        r.delete(redis_key)
    
    # 4. Find wristband
    wristband = db.query(Wristband).filter(Wristband.ticket_id == ticket.id).first()
    wristband_id = wristband.id if wristband else None

    new_log = ScanLog(
        wristband_id=wristband_id,
        gate_id=request.gate_id,
        direction=request.direction,
        is_valid=True,
        scanned_at=datetime.datetime.utcnow()
    )
    db.add(new_log)
    db.commit()
    db.refresh(new_log)
    
    # Call Fraud Service check
    if wristband_id:
        import httpx
        try:
            with httpx.Client() as client:
                client.post(f"http://localhost:8006/fraud/check/{wristband_id}")
        except Exception as e:
            print(f"Error calling Fraud Service: {e}")
    
    return {"status": "success", "direction": request.direction, "message": "Gate access granted"}

@app.get("/monitoring")
def get_monitoring(db: Session = Depends(get_db)):
    # Query from the view for real-time occupancy
    # Since SQLAlchemy models don't auto-read views as models easily without definition,
    # we'll use a direct raw query here for simplicity.
    results = db.execute("SELECT gate_id, total_in, total_out, current_occupancy FROM v_real_time_attendance").fetchall()
    return [{
        "gate_id": r[0],
        "total_in": r[1],
        "total_out": r[2],
        "current_occupancy": r[3]
    } for r in results]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
