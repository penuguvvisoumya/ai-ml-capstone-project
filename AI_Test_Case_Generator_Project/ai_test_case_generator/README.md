# AI Test Case Generator

A small Applied AI application that converts user stories and acceptance criteria into structured, traceable test-case designs. It is aimed at QA engineers who want a reproducible starting point for test design—not a replacement for product-owner review or human test analysis.

## What it does

- Accepts a user story, explicit acceptance criteria, and optional product context.
- Generates positive, negative, boundary, security and usability test designs.
- Links every generated case to an acceptance criterion and reports requirement coverage.
- Offers a deterministic, offline rules mode and optional Groq LLM mode.
- Validates LLM output with Pydantic; untraceable or invalid model cases are discarded.
- Falls back transparently to deterministic rules when `auto` mode cannot reach Groq.
- Exposes a browser UI, FastAPI endpoints, Swagger docs, and JSON/CSV export from the UI.
- Includes automated unit/API tests and a deterministic structural evaluation script.
- Includes Docker support.

## Architecture

```text
Browser UI / REST Client
          |
          v
FastAPI + Pydantic request validation
          |
          v
Generation service (rules / Groq / auto)
      |                         |
      v                         v
Rule-based generator       Groq Chat API
      |                         |
      |                   JSON extraction + schema validation
      |                         |
      +------------+------------+
                   |
                   v
        Traceability / coverage summary
                   |
                   v
             JSON response
```

### Design decisions

1. **Rules mode is the reliable baseline.** It runs without a key or internet connection and provides deterministic, testable behaviour.
2. **Groq is optional.** The app uses Groq's OpenAI-compatible chat completions endpoint. The default model is `openai/gpt-oss-20b`; check the live Groq console for your organisation's available models and quotas.
3. **No fabricated execution.** The application designs test cases. It does not execute tests against a system under test.
4. **Traceability first.** Every positive baseline case is created for each acceptance criterion before optional extra scenarios are added. This protects criterion coverage when the maximum case count is low.
5. **LLM guardrails.** User-provided requirements are treated as untrusted data. The model is asked not to invent limits or requirements, and generated cases are schema-validated and rejected if their acceptance-criterion link does not exactly match an input criterion.
6. **Transparent fallback.** If Groq is not configured or unavailable in `auto` mode, the API marks the response as rule-based and adds a warning.

## Project structure

```text
ai_test_case_generator/
├── app/
│   ├── api/schemas.py
│   ├── core/config.py
│   ├── services/
│   │   ├── generation_service.py
│   │   ├── groq_provider.py
│   │   └── rule_generator.py
│   └── main.py
├── evaluation/
│   ├── sample_input.json
│   └── run_eval.py
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.11 or later
- pip
- Optional: a Groq account/API key for LLM mode
- Optional: Docker for container execution

## Run locally (Windows PowerShell)

From this project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Rules mode works immediately; no API key is needed.

### Optional Groq setup

1. Sign in to [Groq Console](https://console.groq.com/).
2. Create a personal API key at [API Keys](https://console.groq.com/keys).
3. Open your local `.env` and set:

```dotenv
GROQ_API_KEY=your_personal_key_here
GROQ_MODEL=openai/gpt-oss-20b
GROQ_BASE_URL=https://api.groq.com/openai/v1/chat/completions
GROQ_TIMEOUT_SECONDS=30
```

Keep the key private. `.env` is ignored by Git. Do not paste the key into chat, source files, screenshots, README, or GitHub. Groq free-plan limits vary by model and account; check the Groq Console before running repeated requests.

## Start the application

```powershell
python -m uvicorn app.main:app --reload
```

Open:

- Browser UI: <http://127.0.0.1:8000/>
- API documentation: <http://127.0.0.1:8000/docs>
- Health check: <http://127.0.0.1:8000/health>

## API usage

`POST /api/v1/generate`

Example request:

```json
{
  "feature_name": "Account registration",
  "user_story": "As a new customer, I want to create an account so that I can access the application.",
  "acceptance_criteria": [
    "A valid email address and password are required to create an account.",
    "The system must reject an email address that is already registered.",
    "The password must contain at least 12 characters.",
    "Only authenticated users can view account profile details."
  ],
  "context": "Confirm password rules beyond the stated minimum with the product owner.",
  "include_security_tests": true,
  "include_usability_tests": true,
  "max_test_cases": 15,
  "generation_mode": "auto"
}
```

`generation_mode` options:

- `rules`: deterministic, offline generation.
- `groq`: require a configured Groq key; returns an API error if the key is missing or the provider call fails. It never silently disguises rules-generated output as LLM output.
- `auto`: use Groq when configured; if provider generation fails, return rules-based cases with an explicit warning.

Example PowerShell request:

```powershell
$body = Get-Content .\evaluation\sample_input.json -Raw
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/v1/generate -ContentType 'application/json' -Body $body
```

## Run tests

```powershell
python -m pytest -q
```

The Groq API tests use a mocked HTTP transport. They validate request construction, response parsing, schema validation and invalid traceability handling without spending tokens or requiring an API key.

## Run the structural evaluation

```powershell
python -m evaluation.run_eval
```

The script runs five synthetic stories (sign-in, quantity validation, document upload, profile update and search filters) and reports:

- acceptance-criterion traceability coverage;
- the proportion of cases linked to an input criterion;
- cases with non-empty steps and expected results;
- unique-title rate and test-type distribution;
- per-story results and warnings.

A JSON report is written to `evaluation/evaluation_results.json`.

**Important:** these are structural metrics. A 100% criterion-traceability rate does not prove that the tests are correct, complete, non-redundant or effective at finding defects. Human review and execution against a real application are still required.

## Run with Docker

Build:

```powershell
docker build -t ai-test-case-generator .
```

Run without Groq (rules mode):

```powershell
docker run --rm -p 8000:8000 ai-test-case-generator
```

Run with your local `.env` (optional Groq mode):

```powershell
docker run --rm -p 8000:8000 --env-file .env ai-test-case-generator
```

## Verification status

See [`TEST_RESULTS.md`](TEST_RESULTS.md) for the recorded test and evaluation run. The automated suite passed locally; Groq was tested with a mocked HTTP transport, not with a live key. The Dockerfile is included but was not built here because Docker was unavailable in the workspace.

## Limitations and responsible use

- Test cases are drafts, not executed test results.
- Natural-language requirements can be ambiguous; assumptions and warnings must be reviewed.
- Rule-based scenario detection uses transparent keyword heuristics and is not a full requirements-understanding engine.
- LLM output can be incomplete or incorrect even after schema validation.
- Exact boundary values must come from the product requirement; the app avoids inventing them.
- No production deployment, test execution integration, test-management integration, monitoring, model retraining or formal quality benchmark is included.

## Suggested next iterations

1. Add a reviewed gold dataset of user stories and expert-written test cases.
2. Evaluate semantic coverage and expert-rated usefulness against that dataset.
3. Add import/export for Jira or TestRail only after defining a safe mapping and authentication model.
4. Add test execution integration with an approved test environment.
5. Add observability and rate limiting before exposing the app beyond a local/demo environment.

## License

Add a license before public reuse if you want to specify reuse permissions.
