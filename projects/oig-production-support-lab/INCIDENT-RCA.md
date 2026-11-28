# Incident RCA — Connector Authentication Failure

> **Simulated lab incident.** This document does not describe a real bank incident or an Oracle OIG environment.

## Summary

The connector's access-provisioning request failed with **HTTP 401**. The mock target application recorded **AUTHENTICATION_FAILED** because the connector was deliberately configured with an incorrect demo service-account password.

## Evidence timeline (26 November 2026)

| Local time | Source | Event | Interpretation |
| --- | --- | --- | --- |
| 12:20:11 | Connector and target logs | PROVISIONING_SUCCESS | Baseline request acknowledged |
| 12:31:05 | Target log | AUTHENTICATION_FAILED | Manual test with invalid credentials rejected |
| 12:36:03 | Connector | HTTP_ERROR, status=401 | Connector credentials rejected |
| 12:36:03 | Target | AUTHENTICATION_FAILED | Target recorded matching authentication failure |
| 12:37:39 | Connector and target logs | PROVISIONING_SUCCESS | Retried request acknowledged after correction |

Times were recorded in the original personal lab. Raw logs are deliberately **not** committed.

## Root cause

The connector used a deliberately incorrect demo password. The application was reachable, but rejected the service-account authentication.

## Resolution

Restored the correct demo password in the connector configuration and retried the provisioning request.

## Validation

- Health endpoint returned `{"status":"UP"}`, confirming that endpoint was responding.
- Both simulated application and connector logs recorded `PROVISIONING_SUCCESS` at 12:37:39.
- This establishes successful request acknowledgment in **this mock lab**, not actual access assignment.

## Production-support considerations

In an actual IAM environment, validate the target-system account/entitlement state, review service-account lifecycle and credential rotation, identify affected requests, follow approved secret-management procedures, and document corrective/preventive actions. A successful HTTP response alone is insufficient to close a provisioning incident.

## Scope and limitations

The mock server does **not** store users, entitlements, retry state or audit identities. The two log entries with matching timestamps are consistent with the same request; robust production correlation requires request/transaction IDs.
