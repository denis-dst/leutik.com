import subprocess
import time
import os

services = [
    ("Auth Service", "services.auth.main", 8001),
    ("Event Service", "services.event.main", 8002),
    ("Order Service", "services.order.main", 8003),
    ("Ticketing Service", "services.ticketing.main", 8004),
    ("Scanning Service", "services.scanning.main", 8005),
    ("Fraud Service", "services.fraud.main", 8006),
    ("Frontend Service", "services.frontend.main", 8000),
]

processes = []

def kill_on_ports(ports):
    import subprocess
    import sys
    for port in ports:
        if sys.platform == "win32":
            try:
                out = subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode()
                for line in out.strip().split('\n'):
                    parts = line.split()
                    if len(parts) > 4:
                        pid = parts[-1]
                        if pid != "0":
                            print(f"Killing process {pid} on port {port}...")
                            subprocess.run(f"taskkill /F /PID {pid}", shell=True, capture_output=True)
            except:
                pass

kill_on_ports([8001, 8002, 8003, 8004, 8005, 8006, 8000])

for name, module, port in services:
    print(f"Starting {name} on port {port}...")
    p = subprocess.Popen(["python", "-m", module])
    processes.append(p)
    time.sleep(2)  # Give some time for each service to start

print("All services started.")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Stopping services...")
    for p in processes:
        p.terminate()
