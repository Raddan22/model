from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bookings as booking_logic
import db as database


class Handler(BaseHTTPRequestHandler):
    db_path = database.DB_PATH

    def _send_json(self, status_code, payload):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path.startswith("/bookings/"):
            raw_id = self.path.removeprefix("/bookings/").strip("/")
            if not raw_id.isdigit():
                self._send_json(400, {"error": "invalid booking id"})
                return
            conn = database.connect(self.db_path)
            try:
                booking = booking_logic.get_booking(conn, int(raw_id))
            finally:
                conn.close()

            if booking is None:
                self._send_json(404, {"error": "booking not found"})
            else:
                self._send_json(200, booking)
            return

        self._send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/bookings":
            self._send_json(404, {"error": "not found"})
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(400, {"error": "invalid JSON"})
            return

        member_id = data.get("memberId")
        session_id = data.get("sessionId")
        if not isinstance(member_id, int) or not isinstance(session_id, int):
            self._send_json(400, {"error": "memberId and sessionId must be integers"})
            return

        conn = database.connect(self.db_path)
        try:
            created = booking_logic.book_session(conn, member_id, session_id)
            self._send_json(201, created)
        except booking_logic.NotFound as exc:
            self._send_json(404, {"error": str(exc)})
        except booking_logic.NotAllowed as exc:
            body = {"error": str(exc)}
            if exc.existing is not None:
                body["existing"] = exc.existing
            self._send_json(409, body)
        finally:
            conn.close()

    def log_message(self, format, *args):
        return


def main():
    conn = database.connect(Handler.db_path)
    try:
        database.init_db(conn)
    finally:
        conn.close()

    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("FitSession API running on http://127.0.0.1:8000", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
