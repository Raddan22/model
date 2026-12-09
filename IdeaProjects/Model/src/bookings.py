from datetime import datetime, timezone
import json
import sqlite3

VALID_STATES = ("Requested", "Confirmed", "Cancelled", "Completed")

TRANSITIONS = {
    ("Requested", "confirm"): "Confirmed",
    ("Requested", "cancel"): "Cancelled",
    ("Confirmed", "cancel"): "Cancelled",
    ("Confirmed", "complete"): "Completed",
}


class NotAllowed(Exception):
    def __init__(self, message, existing=None):
        super().__init__(message)
        self.existing = existing


class NotFound(Exception):
    pass


def next_state(state, event):
    key = (state, event)
    if key not in TRANSITIONS:
        raise NotAllowed(f"'{event}' is not allowed when booking is {state}")
    return TRANSITIONS[key]


def _free_places(conn, session_id):
    row = conn.execute("SELECT capacity FROM sessions WHERE id = ?", (session_id,)).fetchone()
    if row is None:
        return None
    capacity = row["capacity"]
    used = conn.execute(
        "SELECT COUNT(*) AS cnt FROM bookings WHERE session_id = ? AND status IN ('Requested', 'Confirmed')",
        (session_id,),
    ).fetchone()["cnt"]
    return capacity - used


def _active_booking(conn, member_id, session_id):
    row = conn.execute(
        """
        SELECT id, member_id, session_id, booked_at, status
        FROM bookings
        WHERE member_id = ? AND session_id = ? AND status IN ('Requested', 'Confirmed')
        """,
        (member_id, session_id),
    ).fetchone()
    return dict(row) if row else None


def get_booking(conn, booking_id):
    row = conn.execute(
        "SELECT id, member_id, session_id, booked_at, status FROM bookings WHERE id = ?",
        (booking_id,),
    ).fetchone()
    if row is None:
        return None
    return {
        "id": row["id"],
        "memberId": row["member_id"],
        "sessionId": row["session_id"],
        "bookedAt": row["booked_at"],
        "status": row["status"],
    }


def book_session(conn, member_id, session_id, now=None):
    now = now or datetime.now(timezone.utc)
    booked_at = now.isoformat()

    with conn:
        member = conn.execute("SELECT id FROM members WHERE id = ?", (member_id,)).fetchone()
        session = conn.execute("SELECT id, title FROM sessions WHERE id = ?", (session_id,)).fetchone()
        if member is None or session is None:
            raise NotFound("no such member or session")

        existing = _active_booking(conn, member_id, session_id)
        if existing is not None:
            raise NotAllowed(
                "member already has an active booking for this session",
                existing={
                    "id": existing["id"],
                    "memberId": existing["member_id"],
                    "sessionId": existing["session_id"],
                    "bookedAt": existing["booked_at"],
                    "status": existing["status"],
                },
            )

        free = _free_places(conn, session_id)
        if free is None or free <= 0:
            raise NotAllowed("no free places remaining on this session")

        try:
            cur = conn.execute(
                """
                INSERT INTO bookings (member_id, session_id, booked_at, status)
                VALUES (?, ?, ?, 'Confirmed')
                """,
                (member_id, session_id, booked_at),
            )
        except sqlite3.IntegrityError:
            existing = _active_booking(conn, member_id, session_id)
            raise NotAllowed(
                "member already has an active booking for this session",
                existing=existing,
            ) from None

        booking_id = cur.lastrowid

        payload = json.dumps({"bookingId": booking_id, "memberId": member_id, "sessionId": session_id})
        conn.execute(
            """
            INSERT INTO outbox (event_type, payload, created_at)
            VALUES (?, ?, ?)
            """,
            ("BookingConfirmed", payload, booked_at),
        )

    return get_booking(conn, booking_id)
