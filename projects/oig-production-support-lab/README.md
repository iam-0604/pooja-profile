# IAM Production Support — Connector Troubleshooting Lab

A **Python-based, local IAM provisioning simulation** built to practice practical support skills: health checks, connector failures, log analysis, service-account authentication, recovery checks, and incident documentation.

> **Scope:** This is an educational **mock connector and target application**, **not Oracle Identity Governance (OIG) 12c**, WebLogic, a real bank integration or production IAM experience. It is also separate from the Microsoft Entra ID / FutureBank SSO demonstration. The target returns acknowledgments but **does not create users or persist access**.

## What I practiced

- Investigating HTTP 401 authentication failures without confusing them with timeouts
- Verifying an application's local health endpoint using `curl`
- Searching specific events with `grep` and reviewing recent log lines with `tail`
- Correlating connector and target-side event timestamps
- Retrying after restoring test credentials and verifying both sides acknowledged the request
- Documenting a simulated incident's symptoms, root cause, resolution and limitations

## Architecture

```text
connector.py  -- HTTP Basic Auth / POST /provision -->  target_app.py
     |                                                 |
     v                                                 v
logs/connector.log                              logs/target_app.log

             GET http://127.0.0.1:8080/health
```

The server listens **only on localhost**, port **8080**.

## Repository structure

```text
projects/oig-production-support-lab/
├── README.md
├── target_app.py
├── connector.py
├── health_check.sh
├── TROUBLESHOOTING.md
├── INCIDENT-RCA.md
├── .env.example
└── .gitignore
```

## Run locally

**Requirements:** Python 3.9+ and a terminal (macOS, Linux or another environment with Python and curl). No external libraries are required.

1. Open Terminal 1, go to the project directory, and start the mock target:

   ```bash
   cd projects/oig-production-support-lab
   export LAB_USER=svc_oig_lab
   export LAB_PASSWORD='change-this-local-demo-value'
   python3 target_app.py
   ```

2. Open Terminal 2 in the **same project directory**, using the same demo credentials:

   ```bash
   export LAB_USER=svc_oig_lab
   export LAB_PASSWORD='change-this-local-demo-value'
   bash health_check.sh
   python3 connector.py
   ```

3. Review the generated local logs:

   ```bash
   grep "PROVISIONING_SUCCESS" logs/connector.log
   grep "PROVISIONING_SUCCESS" logs/target_app.log
   ```

**Security:** These are fake, disposable **lab-only** credentials. Do not reuse any real password, paste production data into logs, or commit a `.env` file. Use secret-management facilities in real deployments. The `.gitignore` excludes log files and environment files.

## Reproduce the authentication incident

Keep Terminal 1 running with the correct demo password. In Terminal 2, temporarily use a **different fake password**, and run the connector again:

```bash
export LAB_PASSWORD='intentionally-wrong-demo-value'
python3 connector.py
```

The target should reject the request and record `AUTHENTICATION_FAILED`; the connector records `HTTP_ERROR | status=401`. Restore the original demo password in Terminal 2 and rerun the connector. Cross-check both logs for successful acknowledgment.

Read the [investigation playbook](TROUBLESHOOTING.md) and the [simulated incident RCA](INCIDENT-RCA.md). A future optional scenario covers **timeouts**; it was **not part of the completed 401 lab**.

## Verified learning evidence

The original personal practice run on **26 November 2026** showed HTTP 401 at **12:36:03** and a subsequent successful acknowledgment at **12:37:39**, corroborated by connector and target logs. The incident timeline is documented in [INCIDENT-RCA.md](INCIDENT-RCA.md). Raw log files are intentionally excluded.

## Limitations and next steps

- The target does **not** actually modify accounts or entitlements.
- The mock service has no database, retries, request IDs, reconciliation or Oracle middleware.
- This code is a **sanitized reconstruction of the learning lab**, not a byte-for-byte copy of files stored locally on the learner's Mac.
- Next learning areas: connection timeouts; OIG 12c concepts and troubleshooting; WebLogic, SQL, and Linux support basics.
