# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
  direction LR

  class Member {
    name
    email
    fitnessGoal
  }

  class Coach {
    name
    email
    specialization
  }

  class Session {
    title
    description
    startsAt
    location
    capacity
    /freePlaces
  }

  class Tag {
    name
  }

  class Booking {
    bookedAt
    status: BookingStatus
  }

  class BookingStatus {
    <<enumeration>>
    Requested
    Confirmed
    Cancelled
    Completed
  }

  Coach "1" -- "0..*" Session : conducts
  Member "1" -- "0..*" Booking : makes
  Booking "0..*" -- "1" Session : is for
  Session "0..*" -- "1..*" Tag : has
  Booking ..> BookingStatus
```

### How to read the class diagram

- **Coach — Session:** A Coach conducts 0 or more Sessions; each Session is conducted by exactly 1 Coach.
- **Member — Booking:** A Member makes 0 or more Bookings over time; each Ticket/Booking belongs to exactly 1 Member.
- **Booking — Session:** A Booking is for exactly 1 Session; a Session can have 0 or more Bookings made for it.
- **Session — Tag:** A Session has 1 or more Tags (many-to-many); a Tag can belong to 0 or more Sessions.
- **`/freePlaces`** is a derived attribute: `capacity` minus the count of Bookings in `Requested` or `Confirmed` status. It is computed dynamically, not stored in the database.
- **No composition:** A Booking is linked by plain association to Member and Session, so booking history and session records remain intact even if a session ends or is archived.
- **Rule that the diagram cannot show:** A member can hold at most 1 active booking (`Requested` or `Confirmed`) for the same session (BR-2).

---

## Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    members ||--o{ bookings : makes
    bookings }o--|| sessions : "is for"
    coaches ||--o{ sessions : conducts
    sessions ||--|{ session_tags : has
    tags ||--o{ session_tags : categorizes

    members {
        integer id PK
        text name
        text email UK
        text fitness_goal
    }

    coaches {
        integer id PK
        text name
        text email UK
        text specialization
    }

    sessions {
        integer id PK
        integer coach_id FK
        text title
        text description
        text starts_at
        text location
        integer capacity
    }

    tags {
        integer id PK
        text name UK
    }

    session_tags {
        integer session_id PK, FK
        integer tag_id PK, FK
    }

    bookings {
        integer id PK
        integer member_id FK
        integer session_id FK
        text booked_at
        text status
    }

    outbox {
        integer id PK
        text event_type
        text payload
        text created_at
        text processed_at
    }
```

*Note:* `outbox` is a technical table used to store asynchronous notification tasks reliably inside the same database transaction (explained in Lab 4, ADR-001). Because it is an implementation detail rather than a domain concept, it appears in the ERD only.

---

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
| :--- | :--- | :--- |
| class `Member`, `Coach`, `Session`, `Tag`, `Booking` | tables `members`, `coaches`, `sessions`, `tags`, `bookings` | A domain class becomes a relational table with a plural `snake_