# Troubleshooting playbook — Local IAM connector simulation

> Examples below apply to the Python mock only. Oracle OIG, WebLogic and enterprise connectors have different tooling.

## 1. Is the application responding?

```bash
curl http://127.0.0.1:8080/health
```

Expected: HTTP response body with `"status": "UP"`. This checks the health endpoint only; it does not prove provisioning works.

## 2. Find connector errors and confirmations

From the project directory:

```bash
grep "HTTP_ERROR" logs/connector.log
grep "PROVISIONING_SUCCESS" logs/connector.log
tail -n 5 logs/connector.log
```

## 3. Find target-side evidence

```bash
grep "AUTHENTICATION_FAILED" logs/target_app.log
grep "PROVISIONING_SUCCESS" logs/target_app.log
```

Compare timestamps, users, roles and (when available) transaction IDs across systems. Avoid inferring causation from timestamps alone.

## 4. Interpret common failure types

| Evidence | Meaning | First investigation |
| --- | --- | --- |
| HTTP 401 | Target responded but rejected authentication | Check demo service-account credentials and configuration |
| Connection refused | No listener accepted connection at the specified endpoint | Check process, address, port and service startup |
| Timeout | Response did not arrive before connector timeout | Check target performance, network path and server logs |
| HTTP 200 / success body | Request was acknowledged | Independently verify actual target access in real systems |

## 5. Simulate a timeout (optional next exercise)

Stop the target first, then restart with the **same lab password**:

```bash
TARGET_MODE=slow python3 target_app.py
```

In another terminal with the same `LAB_PASSWORD`:

```bash
CONNECTOR_TIMEOUT=3 python3 connector.py
```

The target intentionally waits **10 seconds**; the connector waits **3 seconds**. It can log a timeout even if the target subsequently records processing success. This demonstrates why blindly retrying a timed-out provisioning request can be unsafe without checking target state/idempotency.

## 6. Incident closure checklist

Record the symptoms, impact, logs, suspected cause, corrective action, after-fix test, actual target entitlement verification (if available), and lessons learned. Keep secrets and raw sensitive logs out of GitHub.
