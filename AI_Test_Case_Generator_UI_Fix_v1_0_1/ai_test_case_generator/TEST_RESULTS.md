# Verification results

Verification was run locally in the project workspace on 7 December 2026 (UI fix release 1.0.1).

## Automated tests

Command:

```powershell
python -m pytest -q
```

Result after UI regression fix: **34 passed**.

The suite covers request validation, deterministic case generation, acceptance-criteria extraction, positive/negative/boundary/security/usability scenarios, numeric boundary parsing, prompt-injection-like input warnings, Groq JSON parsing, mocked Groq HTTP requests, schema validation, traceability rejection, API health/UI/generation routes, explicit-provider errors, auto-mode fallback, configuration validation, and JavaScript escape-sequence regression checks.

## Frontend smoke verification

- Extracted the served inline JavaScript and passed `node --check`.
- Executed the frontend script in a mocked DOM/runtime smoke test.
- Confirmed **Load sample** populates the feature, story and four separate acceptance criteria.
- Confirmed selecting Groq mode sends `generation_mode=groq`, renders returned cases and does not perform a page navigation.
- Confirmed no JavaScript runtime errors in the smoke test.

This verifies client-side wiring with a mocked API response; it does not verify a live browser session on a user's machine or a live Groq request.

## Deterministic evaluation

Command:

```powershell
python -m evaluation.run_eval
```

Dataset: five synthetic user stories and 14 acceptance criteria.

Observed output:

- 38 test cases generated.
- 14/14 acceptance criteria received at least one linked case (100% structural traceability).
- 38/38 cases linked to supplied acceptance criteria.
- 38/38 cases contained steps and an expected result.
- Unique-title rate: 100% across the five synthetic examples.

These are structural checks on a small synthetic dataset. They are **not** a human quality score, semantic coverage score, accuracy metric, proof of defect detection, production benchmark or evidence that the LLM is always correct.

## Groq integration status

The Groq HTTP call and response handling were tested using a mocked HTTP transport. A live Groq request was **not** executed because no personal API key was supplied to the project workspace. Add your own key to a local `.env` file and make a small manual request in `groq` mode to verify that your account has access to the configured model and remaining quota.

## Docker status

A Dockerfile is included. Docker image build/run was not validated in this environment because the Docker CLI was not installed.
