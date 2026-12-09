# Lab 1 — Requirements

![Use Case Diagram](use-case-diagram.svg)

## Actors

| Actor | Kind | Goal |
| :--- | :--- | :--- |
| Member | primary, person | знайти тренування, забронювати місце або скасувати запис |
| Coach | primary, person | опублікувати тренування та вести розклад |
| Notification Service | supporting, external system | надсилати сповіщення про бронювання та скасування |

## Use Case Specification: Book Session

| Field | Content |
| :--- | :--- |
| Primary actor | Member |
| Level | user goal |
| Precondition | The member is signed in. |
| Success guarantee | A Booking with status Confirmed is stored for this member and session, free places on the session are updated, and a notification is queued/sent. |

### Main Success Scenario

1. Member chooses a session from the list of available sessions.
2. System shows the session details, coach, time slot, and number of free places.
3. Member requests a booking for the chosen session.
4. System checks that the member has no active booking for this session and that at least one free place is available.
5. System stores the booking with status Confirmed and decreases free places.
6. System sends a booking notification via Notification Service.
7. System shows the confirmed booking details to the member.

### Extensions

* **4a.** Member already has an active booking for this session: System refuses the new booking and shows the existing booking. The use case ends.
* **4b.** No free places remain on the session: System informs the member that the session is full. The use case continues at step 1.
* **6a.** Notification Service is unavailable: System keeps the confirmed booking and schedules the notification for retry. The use case continues at step 7.