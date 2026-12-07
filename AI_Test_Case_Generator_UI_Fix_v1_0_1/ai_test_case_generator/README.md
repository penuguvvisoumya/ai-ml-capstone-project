# AI Test Case Generator

**An Applied AI project that turns user stories and acceptance criteria into structured, traceable software test-case designs.**

This project was built as a QA engineering / Applied AI learning project. It offers a deterministic offline generator and an optional Groq LLM provider, with a browser interface and REST API. The output is a proposed test design for human review; the application does **not** execute tests against a real product.

> **Project status:** Local prototype / course project. Groq generation has been manually exercised from a local user environment. Production deployment, real-system test execution, monitoring and formal semantic-quality benchmarking are not included.

## Key features

- Accepts a feature name, user story, acceptance criteria and optional product context.
- Produces structured positive, negative, boundary, security and usability test-case designs.
- Includes case ID, title, priority, preconditions, steps, expected result, linked acceptance criterion and rationale.
- Reports acceptance-criteria coverage and a breakdown by test type.
- Provides three generation modes:
  - **Rules:** deterministic offline generation; no API key required.
  - **Groq:** explicit LLM generation; requires a valid Groq API key and reports provider errors instead of silently switching modes.
  - **Auto:** tries Groq when configured and falls back to rules with a warning if the provider is unavailable.
- Validates request and response structures with Pydantic.
- Checks LLM-generated cases against the supplied acceptance criteria; cases with a missing or unrecognised criterion are rejected rather than assigned an invented link.
- Displays results in a browser UI and supports JSON and CSV downloads.
- Exposes interactive API documentation through Swagger UI.
- Includes automated tests, a synthetic evaluation dataset and Docker support.

## How it works

```text
Browser UI / REST client
          |
          v
    FastAPI endpoints
          |
          v
 Pydantic request validation
          |
          v
    Generation service
       /          \
      /            \
     v              v
Rules generator   Groq Chat API
     |              |
     |        JSON parsing + schema validation
     |              |
     +-------+------+
             |
             v
 Acceptance-criteria traceability
             |
             v
 Coverage summary + test-case response
             |
             v
 Browser results / JSON / CSV
```

### Generation modes

| Mode | Behaviour | API key |
|---|---|---|
| `rules` | Uses deterministic rule-based scenarios. | Not required |
| `groq` | Calls the configured Groq chat-completions endpoint. Provider/API failures are returned as errors. | Required |
| `auto` | Uses Groq when configured; on provider failure, returns rules-based cases and an explicit warning. | Optional |

The default generation mode for a new session/request is `rules` so the application remains usable offline.

## Technology stack

- **Language:** Python
- **API:** FastAPI, Uvicorn
- **Data validation:** Pydantic
- **LLM integration:** Groq API using its OpenAI-compatible chat-completions interface
- **Configuration:** `python-dotenv` and environment variables
- **HTTP client:** HTTPX
- **Testing:** pytest, pytest-asyncio
- **Container support:** Docker
- **UI:** HTML, CSS and JavaScript served by FastAPI

Default Groq model configured in `.env.example`: `openai/gpt-oss-20b`. Model availability and account rate limits can change; check your Groq console before use.

## Project structure

```text
ai_test_case_generator/
├── app/
│   ├── api/
│   │   └── schemas.py             # Request/response and test-case schemas
│   ├── core/
│   │   └── config.py              # Environment-based configuration
│   ├── services/
│   │   ├── generation_service.py  # Rules / Groq / Auto selection
│   │   ├── groq_provider.py       # Groq request, parsing and validation
│   │   └── rule_generator.py      # Offline deterministic generation
│   ├── main.py                    # FastAPI routes and browser UI
│   └── __main__.py
├── evaluation/
│   ├── evaluation_dataset.json   # Five synthetic user stories
│   ├── evaluation_results.json   # Recorded structural evaluation output
│   ├── sample_input.json         # Example API request
│   └── run_eval.py               # Evaluation runner
├── tests/                        # Unit and API tests
├── .env.example                  # Safe configuration template (no secret)
├── .gitignore                    # Excludes .env and local artefacts
├── .dockerignore
├── Dockerfile
├── pytest.ini
├── requirements.txt
├── README.md
└── TEST_RESULTS.md
```

## Requirements

- Python 3.11 or later
- pip
- Optional: Groq account/API key for LLM mode
- Optional: Docker for container execution

## Run locally on Windows (PowerShell)

Open PowerShell in the `ai_test_case_generator` project directory.

```powershell
# Create a virtual environment (skip if you are using an existing one)
python -m venv .venv

# Activate it
.\.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Create your local environment file
Copy-Item .env.example .env
```

If `.env` already exists, do not overwrite it: open it and preserve your existing key.

### Configure Groq (optional)

1. Create or sign in to a Groq account.
2. Create a personal API key in the [Groq Console](https://console.groq.com/keys).
3. Open the local `.env` file and set the values:

```dotenv
GROQ_API_KEY=your_personal_groq_key
GROQ_MODEL=openai/gpt-oss-20b
GROQ_BASE_URL=https://api.groq.com/openai/v1/chat/completions
GROQ_TIMEOUT_SECONDS=30
```

**Security:** Never commit `.env`, paste the key into source code, or share it in screenshots/issues. The repository's `.gitignore` excludes `.env`. Only the server reads the key; the browser does not receive it.

### Start the application

```powershell
python -m uvicorn app.main:app --reload
```

Open the following local URLs:

- Browser application: <http://127.0.0.1:8000/>
- Swagger API documentation: <http://127.0.0.1:8000/docs>
- Health check: <http://127.0.0.1:8000/health>

The health endpoint reports whether a Groq key is configured (`llm_configured`). This only confirms that a key is loaded; it does not prove that a live provider request will succeed. To verify Groq, choose **Groq LLM** in the browser and generate a test design.

## Example API request

Endpoint: `POST /api/v1/generate`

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
  "context": "Confirm any password rules beyond the stated minimum with the product owner.",
  "include_security_tests": true,
  "include_usability_tests": true,
  "max_test_cases": 15,
  "generation_mode": "groq"
}
```

### Request constraints

- `user_story`: 20–8,000 characters.
- `acceptance_criteria`: up to 20 non-empty criteria; each criterion is limited to 500 characters.
- `context`: optional; up to 2,000 characters.
- `max_test_cases`: 3–30.
- `generation_mode`: `rules`, `groq` or `auto`.

### Response fields

The response includes:

- `provider_used` and `model_used` so the actual generation provider is visible.
- `test_cases`, each with `case_id`, `title`, `test_type`, `priority`, `preconditions`, `steps`, `expected_result`, `acceptance_criterion` and `rationale`.
- `coverage`, including total criteria, covered criteria, percentage and test-type counts.
- `assumptions` and `warnings` for human review.

## Sample run and observed results

### Live Groq smoke test

A manual run from a local user environment using `openai/gpt-oss-20b` returned:

| Measure | Observed result |
|---|---:|
| Provider | `groq` |
| Model | `openai/gpt-oss-20b` |
| Generated test cases | 9 |
| Acceptance criteria covered | 3 of 4 |
| Structural AC coverage | 75% |

Test-case type distribution in that response:

| Type | Count |
|---|---:|
| Positive | 1 |
| Negative | 3 |
| Boundary | 2 |
| Security | 2 |
| Usability | 1 |

The uncovered criterion in this particular sample was: **“Only authenticated users can view account profile details.”** This illustrates why generated output must be reviewed and why coverage should be checked before using the test design. These numbers describe one observed sample response, not a general model-quality benchmark.

### Deterministic structural evaluation

Run:

```powershell
python -m evaluation.run_eval
```

The included evaluation dataset contains five synthetic stories and 14 acceptance criteria. The recorded local run generated 38 cases and reported:

- 14/14 criteria with at least one linked case (100% structural traceability coverage);
- 38/38 cases linked to an input acceptance criterion;
- 38/38 cases containing steps and an expected result;
- 100% unique-title rate across the five synthetic examples.

These are structural checks on a small synthetic dataset. They are **not** semantic test quality, accuracy, defect-detection effectiveness, user adoption, latency, production performance or proof that an LLM output is correct.

## Run automated tests

```powershell
python -m pytest -q
```

The recorded UI-fix v1.0.1 run passed **34 tests**. Coverage includes request/schema validation, rules generation, boundary handling, Groq JSON parsing, mocked Groq HTTP requests, traceability validation, API routes, fallback behaviour and a JavaScript escape-sequence regression check.

The Groq unit/API tests use a mocked HTTP transport. The separate live Groq smoke-test result above was observed from a local user environment and is not part of the automated test suite.

## Run with Docker

Build the image:

```powershell
docker build -t ai-test-case-generator .
```

Run in offline rules mode:

```powershell
docker run --rm -p 8000:8000 ai-test-case-generator
```

Run with your local Groq environment variables:

```powershell
docker run --rm -p 8000:8000 --env-file .env ai-test-case-generator
```

Docker support is included, but the image build/run has not been validated in the recorded verification environment.

## Known limitations

- Generated cases are design suggestions; they are not executed against an application.
- LLM output may be incomplete, repetitive or incorrect even when it passes schema validation.
- Acceptance-criteria coverage means a case is linked to a criterion; it does not prove the case adequately tests that criterion.
- The deterministic generator uses transparent keyword/rule heuristics and is not a complete requirements-understanding engine.
- Ambiguous requirements may lead to assumptions or missing scenarios. Review them with the product owner or business analyst.
- No production hosting, user authentication for this tool, test-management integration, real-system execution, monitoring, model retraining or formal human-rated quality benchmark is included.
- Groq model access, availability and rate limits depend on the account and may change.

## Future improvements

- Add a reviewed gold dataset of user stories and expert-approved test cases.
- Improve semantic acceptance-criteria coverage, including detection of uncovered requirements.
- Add human review/approval and edit workflows before export.
- Add integrations with Jira or TestRail after defining authentication and field mapping.
- Add real test-execution integration only against an approved test environment.
- Add observability, rate limiting and deployment hardening before exposing the service beyond local/demo use.

## License

No license is currently included. Add an appropriate `LICENSE` file before permitting public reuse or redistribution.
