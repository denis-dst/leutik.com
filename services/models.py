from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, Boolean, BigInteger, Enum, Text
from sqlalchemy.orm import relationship
from .database import Base
import datetime
import uuid
from sqlalchemy.dialects.postgresql import UUID

class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), default="buyer")  # simplified enum as string for now
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Event(Base):
    __tablename__ = "events"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    location = Column(String(255))
    status = Column(String(50), default="draft")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class TicketCategory(Base):
    __tablename__ = "ticket_categories"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"))
    name = Column(String(100), nullable=False)
    price = Column(Numeric(12, 2), nullable=False)
    quota = Column(Integer, nullable=False)
    sold_count = Column(Integer, default=0)

class Order(Base):
    __tablename__ = "orders"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    total_amount = Column(Numeric(12, 2), nullable=False)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

class Payment(Base):
    __tablename__ = "payments"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"))
    method = Column(String(50))
    transaction_id = Column(String(255), unique=True)
    amount = Column(Numeric(12, 2), nullable=False)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"))
    category_id = Column(UUID(as_uuid=True), ForeignKey("ticket_categories.id"))
    serial_number = Column(String(128), unique=True, nullable=False, index=True)
    qr_code_data = Column(Text, nullable=False)
    status = Column(String(50), default="active")
    generated_at = Column(DateTime, default=datetime.datetime.utcnow)

class Wristband(Base):
    __tablename__ = "wristbands"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey("tickets.id"), unique=True)
    rfid_tag_id = Column(String(64), unique=True)
    is_active = Column(Boolean, default=True)
    assigned_at = Column(DateTime, default=datetime.datetime.utcnow)

class ScanLog(Base):
    __tablename__ = "scan_logs"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    wristband_id = Column(UUID(as_uuid=True), ForeignKey("wristbands.id"))
    gate_id = Column(String(50), nullable=False)
    direction = Column(String(20), nullable=False)
    is_valid = Column(Boolean, default=True)
    error_message = Column(Text)
    scanned_at = Column(DateTime, default=datetime.datetime.utcnow)

class FraudAlert(Base):
    __tablename__ = "fraud_alerts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scan_log_id = Column(BigInteger, ForeignKey("scan_logs.id"))
    reason = Column(String(255), nullable=False)
    severity = Column(String(50), default="low")
    detected_at = Column(DateTime, default=datetime.datetime.utcnow)
