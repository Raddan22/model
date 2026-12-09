# AI Usage Log

## Lab 1 — Requirements

| Field | Content |
| :--- | :--- |
| Tool and model | Gemini |
| What existed before | First draft of `README.md`, `use-case-diagram.puml`, and `docs/1-requirements/README.md` for FitSession |
| What I asked | To review the use case diagram and the `Book Session` specification against the course rules (verb + noun naming, primary vs. supporting actors, 3–9 steps without UI details, and extensions) |
| What I accepted | Added extension `4a` for an existing active booking on the same session and extension `6a` for when `Notification Service` is temporarily unavailable; clarified the exact checks in step 4 |
| What I rejected and why | Rejected adding a separate `Log in` use case and a `Payment Provider` actor, because authentication is a precondition ("Member is signed in") and payments are out of scope for this small system |

---

## Lab 2 — Structure and data

| Field | Content |
| :--- | :--- |
| Tool and model | Gemini |
| What existed before | First draft of the domain class diagram, ERD, mapping table, and business rules in `docs/2-structure/README.md` |
| What I asked | To check consistency between Lab 1 and Lab 2, verify multiplicities and crow's-foot notations, and ensure no technical IDs or software components appeared in the domain model |
| What I accepted | Marked `/freePlaces` as a derived attribute so it is not stored in `sessions`; added `notifications` table to support queued retries from extension `6a`; specified enforcement of one active booking per member and session |
| What I rejected and why | Rejected introducing a `User` base class for `Member` and `Coach`, as generalization adds complexity without shared behavior or attributes beyond basic contact fields |

---

## Lab 3 — Behavior

| Field | Content |
| :--- | :--- |
| Tool and model | Gemini |
| What existed before | First draft of the `Book Session` sequence diagram, `Booking` state machine (`Requested`, `Confirmed`, `Cancelled`, `Completed`), and state-event table in `docs/3-behavior/README.md` |
| What I asked | To check that every synchronous message has a reply, verify all state transitions and guards, and identify edge cases in the state-event table |
| What I accepted | Added an explicit `alt` fragment in the sequence diagram for extensions `4a` and `4b`, made the call to `Notification Service` asynchronous (`-)`), and documented race-condition handling when a member cancels right before a coach marks a session completed |
| What I rejected and why | Rejected adding an intermediate `WaitingList` state to the state machine, because the domain rules keep only 4 core states and reject bookings when `freePlaces == 0` |

---

## Lab 4 — Architecture

| Field | Content |
| :--- | :--- |
| Tool and model | Gemini |
| What existed before | First draft of `docs/4-architecture/workspace.dsl` (Structurizr DSL), exported `context.svg` and `containers.svg`, container table, and `ADR-001` |
| What I asked | To verify that persons, external systems, and containers match Lab 1 actors and Lab 3 sequence diagram participants, and to review `ADR-001` for realistic trade-offs |
| What I accepted | Refined relationship labels so each reads as a clear sentence with protocol tags (`JSON/HTTP`, `SQL`, `SMTP/API`), and expanded the `Consequences` section of `ADR-001` with operational costs of storing notifications before sending |
| What I rejected and why | Rejected adding a separate message broker and Redis cache container, since for a single-gym MVP three containers (`Web App`, `API`, `Database`) keep deployment simple |

---

## Lab 5 — Build and check

## Lab 5 — Build and check

| Field | Content |
| :--- | :--- |
| Tool and model | Gemini |
| What existed before | Initial project directory structure (`src/`, `tests/`, `docs/5-build/`) and specifications from Labs 1–4 |
| What I asked | To implement the `Book Session` vertical slice (`src/db.py`, `src/bookings.py`, `src/api.py`) and state machine unit tests (`tests/test_state_machine.py`) in Python 3.12, troubleshoot PowerShell/file-writing issues, verify endpoints (`201`, `409`, `200`), and cross-check the implementation against Labs 1–4 |
| What I accepted | Implemented SQLite schema with `PRAGMA foreign_keys = ON`, `CHECK` constraint on `bookings.status`, partial unique index `one_active_booking`, transactional `outbox` insert (ADR-001), `TRANSITIONS` state machine table, `409 Conflict` returning `existing` booking on extension `4a`, and verified all scenarios via `unittest`, `Invoke-RestMethod`, and browser `GET /bookings/1` |
| What I rejected and why | Rejected implementing full user registration/JWT auth, a `Web App` UI, and endpoints for secondary use cases (`Publish Session`, `Browse Sessions`), because Lab 5 requires one vertical slice (`Book Session`) plus state machine tests |