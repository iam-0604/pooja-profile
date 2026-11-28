"""Simplified HTTP connector for a local IAM production-support lab.

This is a simulation, not an Oracle OIG connector. Uses standard-library
HTTP with a demo service account supplied through environment variables.
"""
import base64
import json
import os
import socket
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "connector.log"


def record(event, detail=""):
    entry = f"{datetime.now():%Y-%m-%d %H:%M:%S} | {event}"
    if detail:
        entry += f" | {detail}"
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(entry + "\n")
    print(entry)


def main():
    password = os.getenv("LAB_PASSWORD")
    if not password:
        raise SystemExit("Set LAB_PASSWORD to a NON-PRODUCTION demo value.")

    username = os.getenv("LAB_USER", "svc_oig_lab")
    endpoint = os.getenv("TARGET_URL", "http://127.0.0.1:8080/provision")
    timeout = float(os.getenv("CONNECTOR_TIMEOUT", "3"))
    payload = {"user": "Anna Schmidt", "role": "SAP_FIN_AP"}
    token = base64.b64encode(
        f"{username}:{password}".encode("utf-8")
    ).decode("ascii")

    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    record("PROVISIONING_STARTED", f"user={payload['user']} | role={payload['role']}")

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8")
            record("PROVISIONING_SUCCESS", f"response={body}")
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        record("HTTP_ERROR", f"status={error.code} | response={body}")
    except (socket.timeout, TimeoutError):
        record("TIMEOUT_ERROR", f"timeout_seconds={timeout}")
    except urllib.error.URLError as error:
        if isinstance(error.reason, TimeoutError):
            record("TIMEOUT_ERROR", f"timeout_seconds={timeout}")
        else:
            record("CONNECTION_ERROR", f"reason={error.reason}")


if __name__ == "__main__":
    main()
