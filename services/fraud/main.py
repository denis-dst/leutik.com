from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import ScanLog, FraudAlert
import uuid
import datetime
from typing import List

app = FastAPI(title="Leutik Fraud Prevention & Monitoring Service")

@app.get("/")
def health_check():
    return {"status": "ok", "service": "Fraud Service"}

@app.post("/fraud/check/{wristband_id}")
def check_fraud(wristband_id: uuid.UUID, db: Session = Depends(get_db)):
    # 1. Check for multiple 'in' attempts within 5 minutes
    five_min_ago = datetime.datetime.utcnow() - datetime.timedelta(minutes=5)
    recent_logs = db.query(ScanLog).filter(
        ScanLog.wristband_id == wristband_id,
        ScanLog.scanned_at > five_min_ago,
        ScanLog.direction == "in"
    ).all()
    
    if len(recent_logs) > 2:
        # Fraud Alert: Double entry attempt
        alert = FraudAlert(
            scan_log_id=recent_logs[-1].id,
            reason="Multiple IN scans detected for same wristband",
            severity="high"
        )
        db.add(alert)
        db.commit()
        return {"fraud_alert": True, "reason": "High entry attempts detected"}
    
    return {"fraud_alert": False}

@app.get("/alerts")
def list_alerts(db: Session = Depends(get_db)):
    alerts = db.query(FraudAlert).order_by(FraudAlert.detected_at.desc()).limit(100).all()
    return [{
        "id": str(a.id),
        "reason": a.reason,
        "severity": a.severity,
        "detected_at": a.detected_at
    } for a in alerts]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
