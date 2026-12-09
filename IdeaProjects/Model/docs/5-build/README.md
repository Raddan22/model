# Lab 5: Vertical Slice Implementation — UC2 ("Book Session")

## 1. Огляд реалізації
У межах 5-ї лабораторної роботи реалізовано робочий вертикальний зріз сценарію **UC2: Book Session** для системи управління фітнес-тренуваннями **FitSession**. Реалізація базується виключно на стандартній бібліотеці Python 3.12 (`http.server`, `sqlite3`, `json`, `unittest`) без сторонніх залежностей.

### Відповідність попереднім моделям (Трасування)
* **C4 (Container / Component):**
  * `src/api.py` — HTTP-адаптер (`ThreadingHTTPServer`), що обробляє REST-запити (`POST /bookings`, `GET /bookings/{id}`) та транслює доменні винятки у відповідні HTTP-статуси (`201`, `400`, `404`, `409`).
  * `src/bookings.py` — шар бізнес-логіки та доменних правил: перевірка існування сутностей, контроль місткості сесії (`capacity`), запобігання дублюванню активних бронювань (розширення `4a`) та керування таблицею переходів станів (`TRANSITIONS`).
  * `src/db.py` — шар персистентності (SQLite), що ініціалізує схему БД, забезпечує цілісність зовнішніх ключів (`PRAGMA foreign_keys = ON`) та виконує початкове заповнення тестовими даними.
* **ERD (Схема даних):**
  * Реалізовано таблиці `members`, `coaches`, `sessions`, `bookings` та `outbox`.
  * Унікальний частковий індекс `one_active_booking ON bookings(member_id, session_id) WHERE status IN ('Requested', 'Confirmed')` на рівні БД дублює захист від повторного бронювання тієї самої сесії.
* **State Machine (Стан-машина `Booking`):**
  * Дозволені переходи зафіксовані у словнику `TRANSITIONS`:
    * `Requested` + `confirm` -> `Confirmed`
    * `Requested` + `cancel` -> `Cancelled`
    * `Confirmed` + `cancel` -> `Cancelled`
    * `Confirmed` + `complete` -> `Completed`
  * Усі інші комбінації `(state, event)` відхиляються винятком `NotAllowed`.
* **ADR-001 (Transactional Outbox):**
  * Створення запису в таблиці `bookings` та публікація доменної події `BookingConfirmed` у таблицю `outbox` виконуються атомарно в межах однієї транзакції SQLite (`with conn:`).

---

## 2. Інструкція із запуску та тестування

### Вимоги
* Python 3.12+ (перевірено на Python 3.12.10)

### Запуск модульних тестів стан-машини
```powershell
python -m unittest discover -s tests -v