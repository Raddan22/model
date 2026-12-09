# Lab 4 — Architecture

## System context view

![System Context View](context.svg)

## Container view

![Container View](containers.svg)

## Containers

| Container | Technology | What it is responsible for |
| :--- | :--- | :--- |
| Web App | HTML, JavaScript | Browser UI for members and coaches; no business rules |
| API | Python | Business rules, booking checks, booking state transitions, and REST API |
| Database | SQLite | Persists members, coaches, sessions, bookings, and queued outbox notifications |

## ADR-001: Store notifications in outbox before sending

Status: accepted

Context. When a member books a session or cancels a booking, the system needs to notify through `Notification Service` (extension 6a of `Book Session`). Because an external notification service can be slow or temporarily unavailable, calling it synchronously during the booking request could delay or fail the booking.

Decision. The `API` writes the notification record into the `outbox` table inside the same database transaction as the `Booking` change, rather than waiting on `Notification Service` during the HTTP request. A background worker or retry job reads pending items from `outbox` and sends them.

Consequences.
- Bookings are not lost or rejected when `Notification Service` is temporarily down.
- API responses remain fast because they do not block on external network calls.
- Adds the `outbox` table and a retry/delivery mechanism to operate and monitor.
- If a delivery attempt succeeds right before a crash prior to marking the record processed, a duplicate notification may be sent.

Alternatives that were rejected. Calling `Notification Service` synchronously inside the booking request is simpler, but makes booking creation depend directly on external service availability and latency. Using a separate message broker container adds extra infrastructure to run and monitor for a small single-gym system.