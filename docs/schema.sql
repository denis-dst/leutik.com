-- Enterprise Event Ticketing System Schema (PostgreSQL)

-- Enums for Status
CREATE TYPE user_role AS ENUM ('admin', 'staff', 'buyer');
CREATE TYPE event_status AS ENUM ('draft', 'published', 'cancelled', 'completed');
CREATE TYPE order_status AS ENUM ('pending', 'paid', 'cancelled', 'expired');
CREATE TYPE payment_status AS ENUM ('pending', 'success', 'failed');
CREATE TYPE ticket_status AS ENUM ('active', 'redeemed', 'cancelled');
CREATE TYPE scan_direction AS ENUM ('in', 'out');

-- Users Table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role user_role DEFAULT 'buyer',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Events Table
CREATE TABLE events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE NOT NULL,
    location VARCHAR(255),
    status event_status DEFAULT 'draft',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Ticket Categories Table
CREATE TABLE ticket_categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id UUID REFERENCES events(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    price DECIMAL(12, 2) NOT NULL,
    quota INTEGER NOT NULL,
    sold_count INTEGER DEFAULT 0,
    CHECK (sold_count <= quota)
);

-- Orders Table
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    total_amount DECIMAL(12, 2) NOT NULL,
    status order_status DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Payments Table
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id UUID REFERENCES orders(id),
    method VARCHAR(50),
    transaction_id VARCHAR(255) UNIQUE,
    amount DECIMAL(12, 2) NOT NULL,
    status payment_status DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tickets Table
CREATE TABLE tickets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id UUID REFERENCES orders(id),
    category_id UUID REFERENCES ticket_categories(id),
    serial_number VARCHAR(128) UNIQUE NOT NULL,
    qr_code_data TEXT NOT NULL,
    status ticket_status DEFAULT 'active',
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Wristbands Table (Redemption)
CREATE TABLE wristbands (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    ticket_id UUID REFERENCES tickets(id) UNIQUE,
    rfid_tag_id VARCHAR(64) UNIQUE,
    is_active BOOLEAN DEFAULT TRUE,
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Gate Scanning Logs
CREATE TABLE scan_logs (
    id BIGSERIAL PRIMARY KEY,
    wristband_id UUID REFERENCES wristbands(id),
    gate_id VARCHAR(50) NOT NULL,
    direction scan_direction NOT NULL,
    is_valid BOOLEAN DEFAULT TRUE,
    error_message TEXT,
    scanned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Fraud Detection Alerts
CREATE TABLE fraud_alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scan_log_id BIGINT REFERENCES scan_logs(id),
    reason TEXT NOT NULL,
    severity VARCHAR(20),
    detected_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for High Performance
CREATE INDEX idx_tickets_serial ON tickets(serial_number);
CREATE INDEX idx_tickets_order_id ON tickets(order_id);
CREATE INDEX idx_scan_logs_wristband_id ON scan_logs(wristband_id);
CREATE INDEX idx_scan_logs_scanned_at ON scan_logs(scanned_at DESC);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_ticket_categories_event_id ON ticket_categories(event_id);

-- Real-time crowd monitoring view
CREATE OR REPLACE VIEW v_real_time_attendance AS
SELECT 
    gate_id,
    SUM(CASE WHEN direction = 'in' THEN 1 ELSE 0 END) as total_in,
    SUM(CASE WHEN direction = 'out' THEN 1 ELSE 0 END) as total_out,
    (SUM(CASE WHEN direction = 'in' THEN 1 ELSE 0 END) - SUM(CASE WHEN direction = 'out' THEN 1 ELSE 0 END)) as current_occupancy
FROM scan_logs
WHERE is_valid = TRUE
GROUP BY gate_id;
