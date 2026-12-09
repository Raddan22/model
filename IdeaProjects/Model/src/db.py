import sqlite3

DB_PATH = "fitsession.db"


def connect(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(conn):
    with conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                fitness_goal TEXT
            );

            CREATE TABLE IF NOT EXISTS coaches (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                specialization TEXT
            );

            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY,
                coach_id INTEGER NOT NULL REFERENCES coaches(id),
                title TEXT NOT NULL,
                description TEXT,
                starts_at TEXT NOT NULL,
                location TEXT NOT NULL,
                capacity INTEGER NOT NULL CHECK (capacity >= 1)
            );

            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY,
                member_id INTEGER NOT NULL REFERENCES members(id),
                session_id INTEGER NOT NULL REFERENCES sessions(id),
                booked_at TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('Requested', 'Confirmed', 'Cancelled', 'Completed'))
            );

            CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking
            ON bookings(member_id, session_id)
            WHERE status IN ('Requested', 'Confirmed');

            CREATE TABLE IF NOT EXISTS outbox (
                id INTEGER PRIMARY KEY,
                event_type TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL,
                processed_at TEXT
            );

            INSERT OR IGNORE INTO members (id, name, email, fitness_goal) VALUES
                (1, 'Olena Koval', 'olena@example.com', 'Strength'),
                (2, 'Taras Melnyk', 'taras@example.com', 'Endurance');

            INSERT OR IGNORE INTO coaches (id, name, email, specialization) VALUES
                (1, 'Andrii Bondar', 'andrii@example.com', 'CrossFit');

            INSERT OR IGNORE INTO sessions (id, coach_id, title, description, starts_at, location, capacity) VALUES
                (1, 1, 'Morning Strength', 'Full body barbell workout', '2026-12-15T09:00:00Z', 'Hall A', 2),
                (2, 1, 'Private Mobility', '1-on-1 mobility session', '2026-12-15T11:00:00Z', 'Room 2', 1);
            """
        )