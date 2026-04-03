from .database import engine, Base
from .models import * # Import all models to create tables 
import os
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()

def init_db():
    print("Initialising database...")
    
    # 1. Create Enums and Extensions (from schema.sql raw)
    with engine.connect() as conn:
        print("Crating enums and extensions...")
        try:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS \"pgcrypto\""))
            conn.execute(text("CREATE TYPE user_role AS ENUM ('admin', 'staff', 'buyer')"))
            conn.execute(text("CREATE TYPE event_status AS ENUM ('draft', 'published', 'cancelled', 'completed')"))
            conn.execute(text("CREATE TYPE order_status AS ENUM ('pending', 'paid', 'cancelled', 'expired')"))
            conn.execute(text("CREATE TYPE payment_status AS ENUM ('pending', 'success', 'failed')"))
            conn.execute(text("CREATE TYPE ticket_status AS ENUM ('active', 'redeemed', 'cancelled')"))
            conn.execute(text("CREATE TYPE scan_direction AS ENUM ('in', 'out')"))
            conn.commit()
        except Exception as e:
            print(f"Enums migth already exist: {e}")
            conn.rollback()

    # 2. Create All Tables (SQLAlchemy)
    print("Creating tables via SQLAlchemy...")
    Base.metadata.create_all(bind=engine)
    
    # 3. Create Real-time View
    with engine.connect() as conn:
        print("Creating v_real_time_attendance view...")
        try:
            view_sql = """
            CREATE OR REPLACE VIEW v_real_time_attendance AS
            SELECT 
                gate_id,
                SUM(CASE WHEN direction = 'in' THEN 1 ELSE 0 END) as total_in,
                SUM(CASE WHEN direction = 'out' THEN 1 ELSE 0 END) as total_out,
                (SUM(CASE WHEN direction = 'in' THEN 1 ELSE 0 END) - SUM(CASE WHEN direction = 'out' THEN 1 ELSE 0 END)) as current_occupancy
            FROM scan_logs
            WHERE is_valid = TRUE
            GROUP BY gate_id;
            """
            conn.execute(text(view_sql))
            conn.commit()
            print("View created successfully.")
        except Exception as e:
            print(f"Error creating view: {e}")
            conn.rollback()

if __name__ == "__main__":
    init_db()
