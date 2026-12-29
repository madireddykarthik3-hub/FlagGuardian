---
name: flagguardian
description: AI-assisted release safety workflow for monitoring simulated or connected application metrics, comparing stable and experimental feature-flag performance, generating a Gemini incident analysis, requesting human approval, and coordinating a Flagsmith rollback with recovery verification. Use when a developer wants to assess a risky feature-flag rollout or investigate release degradation.
---

# FlagGuardian — Release Safety Agent

## Purpose

FlagGuardian helps a developer evaluate a feature-flagged release and follow a cautious incident-response workflow. It combines performance metrics, an AI-generated explanation, an explicit human decision, a Flagsmith feature-state change, and post-change verification.

This repository is a **local demonstration prototype**. Its checkout traffic is simulated. Do not describe its measurements as production telemetry or claim that it monitors arbitrary production systems out of the box.

## Capabilities

- Read stable and experimental checkout metrics from the application's SQLite event store.
- Compare request counts, success rates, error rates, and average latency.
- Ask Google Gemini to summarize the supplied metrics, identify uncertainty, and recommend an action.
- Inspect the current `new_checkout` feature flag through Flagsmith.
- Present a rollback decision for explicit human approval or rejection.
- If approved, request the Flagsmith feature-state change and verify that the flag is disabled.
- Run a fresh batch of simulated checkout requests and record recovery results.
- Preserve incident and decision history in SQLite.

## Required configuration

The application expects these environment variables in a local `.env` file:

- `FLAGSMITH_ENVIRONMENT_KEY`: Flagsmith environment SDK key for the development environment.
- `FLAGSMITH_MANAGEMENT_KEY`: Flagsmith Management API key with the permissions required to update the target feature state.
- `GEMINI_API_KEY`: Google Gemini API key.
- `GEMINI_MODEL`: Gemini model identifier supported by the configured Google GenAI SDK/account.

Never request that a user paste secrets into a chat, issue, log, or source file. Keep credentials in the local environment and never commit `.env`.

## Operating procedure

1. **Establish scope.** Confirm the target environment and feature flag. The demo defaults to `new_checkout`. Do not assume a production environment.
2. **Check configuration.** Confirm that the Flask application is running and that Flagsmith and Gemini credentials are configured locally. Do not print or expose secret values.
3. **Collect evidence.** Read `/api/metrics` and `/api/flag-status`. Distinguish stable (`Old`) from experimental (`New`) measurements. If either version has fewer than 20 requests, collect more demonstration traffic before asking for an AI analysis.
4. **Assess risk.** Use the application's configured threshold as a screening signal: the experimental error rate exceeds 15% and is more than 10 percentage points above stable checkout while the feature is enabled. Treat this as a demo rule, not a universal production SLO.
5. **Generate analysis.** Call the application's analysis workflow. The model must use only supplied metrics, avoid inventing measurements, state uncertainty about causes, and recommend monitoring when evidence is insufficient.
6. **Explain the proposed action.** Present the observed values, the comparison, the reason for any recommendation, and the potential impact. Do not imply that an AI recommendation is proof of root cause.
7. **Require human approval.** Never disable a flag solely because the model recommends it. The developer must explicitly approve the rollback through the application's approval flow. Rejection must leave the feature flag unchanged.
8. **Execute cautiously.** On approval, the application requests that Flagsmith disable `new_checkout` and checks the resulting flag status. If the update cannot be verified, stop and report the uncertain state. Do not blindly retry or claim success.
9. **Verify recovery.** After a verified rollback, the demo runs 50 fresh simulated checkout requests. Report the observed request count, error rate, success rate, and latency. Label the outcome as recovered only if the application's verification conditions pass; otherwise say that additional monitoring is required.
10. **Record outcome.** Preserve the decision and recovery outcome in the incident history. Report errors without exposing credentials or sensitive response data.

## Safety rules

- Human approval is mandatory before any feature-state mutation.
- Never perform an unapproved rollback, enable/disable a flag speculatively, or change a different feature.
- Confirm the intended Flagsmith environment and feature before mutation.
- Do not expose API keys, environment variables, database secrets, or authorization headers.
- Do not claim that simulated requests represent real customers, real payments, or production traffic.
- Do not claim root cause from correlation alone.
- If metrics are missing, stale, inconsistent, or below the minimum sample threshold, recommend gathering evidence rather than taking action.
- If Flagsmith returns an error or the post-update state cannot be verified, stop and report the result as unverified.
- Treat all generated analysis as advisory. The developer remains responsible for the decision.
- This prototype is not a substitute for production monitoring, access control, audit controls, staged rollout policy, or an incident-response platform.

## Local application interface

The Flask demo exposes these routes:

| Route | Method | Purpose |
|---|---|---|
| `/` | GET | Release-monitoring dashboard |
| `/shop` | GET | Simulated demo store |
| `/api/flag-status` | GET | Current `new_checkout` state |
| `/api/metrics` | GET | Aggregate, stable, and experimental metrics |
| `/api/checkout` | POST | One simulated checkout request |
| `/api/simulate` | POST | Generate 50 simulated requests |
| `/api/analyze` | POST | Gemini incident analysis |
| `/api/decision` | POST | Human approve/reject decision |
| `/api/incidents` | GET | Recorded incident history |

## Example prompts

- "Compare the stable and experimental checkout metrics and summarize the risk. Do not change any feature flags."
- "Explain the latest FlagGuardian incident using only the recorded metrics."
- "Prepare the rollback recommendation for developer review."
- "The developer has approved disabling new_checkout. Execute the configured approval workflow and verify the resulting flag state."
- "Summarize the recovery test results and clearly state whether the verification conditions passed."

## Project source

The complete application source, tests, and local setup instructions are included alongside this skill. See `AGENSI_SETUP.md` and `README.md`.
