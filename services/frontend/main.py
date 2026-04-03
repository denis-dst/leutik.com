from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

app = FastAPI(title="Leutik Frontend Static Service")

# Create frontend directory if not exists
os.makedirs("frontend", exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/auth_helper.js")
def read_auth_helper():
    return FileResponse("frontend/auth_helper.js")

@app.get("/")
def read_index():
    return FileResponse("frontend/index.html")

@app.get("/event/{event_id}")
def read_event(event_id: str):
    return FileResponse("frontend/event.html")

@app.get("/checkout")
def read_checkout():
    return FileResponse("frontend/checkout.html")

@app.get("/ticket-view")
def read_ticket():
    return FileResponse("frontend/ticket-view.html")

@app.get("/my-tickets")
def read_my_tickets():
    return FileResponse("frontend/my-tickets.html")

@app.get("/redeem")
def read_redeem_booth():
    return FileResponse("frontend/redeem.html")

@app.get("/gate")
def read_gate_scanner():
    return FileResponse("frontend/gate.html")

@app.get("/admin")
def read_admin():
    return FileResponse("frontend/dashboard.html")

@app.get("/fraud")
def read_fraud():
    return FileResponse("frontend/fraud.html")

@app.get("/system-admin")
def read_system_admin():
    return FileResponse("frontend/system_admin.html")

@app.get("/login")
def read_login():
    return FileResponse("frontend/login.html")

@app.get("/register")
def read_register():
    return FileResponse("frontend/register.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
