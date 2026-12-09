# Lab 3 — Behavior

## Sequence diagram: UC2 Book Session

```mermaid
sequenceDiagram
    actor Member
    participant Web as Web App
    participant API
    participant DB as Database
    participant Notify as Notification Service

    Note over Member, Web: Available sessions list is already loaded (steps 1-2)
    Member->>Web: bookSession(session, details)
    Web->>API: POST /bookings
    API->>DB: read session, active bookings count, and member active booking
    DB-->>API: rows
    alt member already has an active booking (4a)
        API-->>Web: 409 Conflict, with existing booking
        Web-->>Member: shows existing booking
    else no free places on session (4b)
        API-->>Web: 409 Conflict, with reason
        Web-->>Member: informs session is full
    else booking is allowed
        API->>DB: insert booking (Confirmed) and notification in outbox
        DB-->>API: saved
        API-->>Web: 201 Created, with booking
        Web-->>Member: shows confirmed booking details
        Note over API, Notify: asynchronously outside main request
        API-)Notify: send booking confirmation
    end
```

How it follows the use case:

| Use case | In the diagram |
|---|---|
| steps 1–2: Member views and chooses a session | Note at the top (`Available sessions list is already loaded (steps 1-2)`) |
| steps 3–4: Member requests booking; system checks rules | `bookSession(...)`, `POST /bookings`, read from `Database` |
| extension 4a: Member already has an active booking | First `alt` branch: `409 Conflict` with existing booking |
| extension 4b: No free places left on session | Second `alt` branch: `409 Conflict` with reason |
| steps 5 and 7: Store booking and show confirmation | Third `alt` branch: insert to `Database`, `201 Created`, show details |
| step 6 and extension 6a: Notify and handle delay/outage | Stored with booking in `Database` and sent asynchronously via `Notification Service` (`-)`) |

## State machine: Booking

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Requested : requestBooking / queueNotification
    Requested --> Confirmed : confirm [freePlaces > 0] / notifyMember
    Requested --> Cancelled : cancel / notifyMember
    Confirmed --> Cancelled : cancel / freePlaceAndNotify
    Confirmed --> Completed : complete / queueSummary
    Cancelled --> [*]
    Completed --> [*]
```

The states are the values of the enumeration in the [class diagram](../2-structure/README.md).

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the user gets an
error, nothing changes), **ignore** (nothing changes, no error) or **n/a** (the event cannot occur in this state).
No cell stays empty.

| State \ Event | confirm | cancel | complete |
|---|---|---|---|
| **Requested** | → Confirmed, if freePlaces > 0; else reject | → Cancelled | reject |
| **Confirmed** | reject | → Cancelled (F1) | → Completed |
| **Cancelled** | reject (F2) | reject | reject |
| **Completed** | reject | reject | reject |

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | `Confirmed x cancel` | A member can cancel after a booking was already confirmed, freeing a place for another member. | Allowed in the state machine (`Confirmed --> Cancelled : cancel / freePlaceAndNotify`) so the spot becomes available again. |
| **F2** | `Cancelled x confirm` | A coach or client may act on a stale screen right after a booking is cancelled. | Reject with a conflict error and check the current booking state in the database at action time. |

## Tests that follow from the model (optional now — you automate at least one in Lab 5)

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | requestBooking, confirm | Confirmed | the main path |
| TC2 | cancel on a Cancelled booking | rejected, stays Cancelled | a "reject" cell (F2) |