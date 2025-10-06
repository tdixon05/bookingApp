CREATE TABLE business (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    brand_color TEXT NOT NULL DEFAULT '#0E7490',
    timezone TEXT NOT NULL DEFAULT 'America/New_York',
    admin_email TEXT NOT NULL UNIQUE,
    admin_password_hash TEXT NOT NULL
);

CREATE TABLE service (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL,
    price_cents INTEGER NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE staff (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE availability_rule (
    id TEXT PRIMARY KEY,
    staff_id TEXT NOT NULL REFERENCES staff(id) ON DELETE CASCADE,
    weekday SMALLINT NOT NULL CHECK (weekday BETWEEN 0 AND 6),
    start_time TIME NOT NULL,
    end_time TIME NOT NULL
);

CREATE TABLE blackout (
    id TEXT PRIMARY KEY,
    date DATE NOT NULL UNIQUE,
    reason TEXT
);

CREATE TYPE booking_status AS ENUM ('confirmed', 'cancelled', 'completed');

CREATE TABLE booking (
    id TEXT PRIMARY KEY,
    service_id TEXT NOT NULL REFERENCES service(id),
    staff_id TEXT NOT NULL REFERENCES staff(id),
    customer_name TEXT NOT NULL,
    customer_email TEXT NOT NULL,
    start_at TIMESTAMPTZ NOT NULL,
    end_at TIMESTAMPTZ NOT NULL,
    status booking_status NOT NULL DEFAULT 'confirmed',
    cancel_token TEXT NOT NULL UNIQUE,
    reschedule_token TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TYPE notification_type AS ENUM ('confirmation', 'reminder_24h', 'reminder_2h');
CREATE TYPE notification_status AS ENUM ('pending', 'sent', 'failed');

CREATE TABLE notification_log (
    id TEXT PRIMARY KEY,
    booking_id TEXT NOT NULL REFERENCES booking(id) ON DELETE CASCADE,
    type notification_type NOT NULL,
    status notification_status NOT NULL DEFAULT 'pending',
    scheduled_for TIMESTAMPTZ NOT NULL,
    sent_at TIMESTAMPTZ,
    metadata TEXT
);
