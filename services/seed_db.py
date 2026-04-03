from services.database import SessionLocal
from services.models import Event, TicketCategory
import datetime
import uuid

def seed():
    db = SessionLocal()
    try:
        # Check if events already exist
        if db.query(Event).count() > 0:
            print("Database already seeded.")
            return

        print("Seeding database...")
        
        # Event 1
        ev1 = Event(
            id=uuid.uuid4(),
            name="Electronic Future 2026",
            description="Experience the most immersive electronic music festival of the year.",
            start_time=datetime.datetime(2026, 12, 12, 18, 0),
            end_time=datetime.datetime(2026, 12, 13, 2, 0),
            location="GBK Stadium, Jakarta",
            status="published"
        )
        db.add(ev1)
        
        # Categories for Event 1
        db.add(TicketCategory(event_id=ev1.id, name="VVIP Experience", price=2500000, quota=500))
        db.add(TicketCategory(event_id=ev1.id, name="Gold Reserved", price=1200000, quota=2000))
        db.add(TicketCategory(event_id=ev1.id, name="Festival (Standing)", price=450000, quota=5000))

        # Event 2
        ev2 = Event(
            id=uuid.uuid4(),
            name="Neo-Innovate Summit",
            description="The premier tech conference for visionaries and innovators.",
            start_time=datetime.datetime(2026, 10, 5, 9, 0),
            end_time=datetime.datetime(2026, 10, 6, 17, 0),
            location="Digital Palace, Singapore",
            status="published"
        )
        db.add(ev2)
        
        # Categories for Event 2
        db.add(TicketCategory(event_id=ev2.id, name="Full Delegate", price=1500000, quota=1000))
        db.add(TicketCategory(event_id=ev2.id, name="Standard Pass", price=800000, quota=3000))

        db.commit()
        print("Seeding completed successfully.")
    except Exception as e:
        print(f"Error seeding: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed()
