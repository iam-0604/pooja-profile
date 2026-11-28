"""Local HTTP mock target for IAM connector-support practice.

Not Oracle Identity Governance or a production application.
It acknowledges requests but does not persist accounts or entitlements.
"""
import base64
import hmac
import json
import os
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "target_app.log"


def record(event, detail=""):
    entry = f"{datetime.now():%Y-%m-%d %H:%M:%S} | {event}"
    if detail:
        entry += f" | {detail}"
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(entry + "\n")
    print(entry, flush=True)


class TargetHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Avoid noisy default HTTP logs. Never log Authorization headers.
        pass

    def respond(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            # A timed-out connector may close the socket before this reply.
            record("CLIENT_DISCONNECTED", "Response could not be delivered")

    def do_GET(self):
        if self.path != "/health":
            return self.respond(404, {"status": "NOT_FOUND"})
        return self.respond(200, {
            "status": "UP",
            "application": "FutureBank Target Application"
        })

    def do_POST(self):
        if self.path != "/provision":
            return self.respond(404, {"status": "NOT_FOUND"})

        user = os.environ["LAB_USER"]
        password = os.environ["LAB_PASSWORD"]
        expected = "Basic " + base64.b64encode(
            f"{user}:{password}".encode("utf-8")
        ).decode("ascii")
        supplied = self.headers.get("Authorization", "")

        if not hmac.compare_digest(supplied, expected):
            record("AUTHENTICATION_FAILED", "Connector service account rejected")
            return self.respond(401, {
                "status": "FAILED", "error": "Authentication failed"
            })

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 10000:
                raise ValueError("Invalid payload length")
            payload = json.loads(self.rfile.read(length))
            username = payload["user"]
            role = payload["role"]
            if not isinstance(username, str) or not isinstance(role, str):
                raise ValueError("User and role must be strings")
        except (ValueError, KeyError, json.JSONDecodeError):
            record("INVALID_REQUEST", "Provisioning payload rejected")
            return self.respond(400, {
                "status": "FAILED", "error": "Invalid provisioning payload"
            })

        # Optional scenario: delayed server-side processing (10 seconds).
        if os.getenv("TARGET_MODE", "normal") == "slow":
            time.sleep(10)

        record("PROVISIONING_SUCCESS", f"user={username} | role={role}")
        self.respond(200, {
            "status": "SUCCESS",
            "user": username,
            "role": role,
            "message": "Access provisioned successfully"
        })


if __name__ == "__main__":
    if not os.getenv("LAB_PASSWORD"):
        raise SystemExit("Set LAB_PASSWORD to a NON-PRODUCTION demo value.")
    os.environ.setdefault("LAB_USER", "svc_oig_lab")
    server = ThreadingHTTPServer(("127.0.0.1", 8080), TargetHandler)
    print("Mock target listening on http://127.0.0.1:8080", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping target.")
    finally:
        server.server_close()
