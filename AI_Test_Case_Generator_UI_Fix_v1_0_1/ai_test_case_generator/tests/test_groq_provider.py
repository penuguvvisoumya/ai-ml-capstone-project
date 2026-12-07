import json

import httpx
import pytest

from app.api.schemas import GenerateRequest
from app.core.config import Settings
from app.services.groq_provider import _extract_json, generate_with_groq


def _groq_payload(cases):
    return {"choices": [{"message": {"content": json.dumps({"test_cases": cases, "assumptions": [], "warnings": []})}}]}


def _valid_case(criterion):
    return {
        "case_id": "ignored-id",
        "title": "Verify valid account registration",
        "test_type": "positive",
        "priority": "high",
        "preconditions": ["Registration page is available."],
        "steps": ["Open registration.", "Submit valid registration data."],
        "expected_result": "The account is created and confirmation is displayed.",
        "acceptance_criterion": criterion,
        "rationale": "Checks the positive path for the criterion.",
    }


def test_extract_json_from_plain_and_markdown_responses():
    expected = {"test_cases": [], "assumptions": [], "warnings": []}
    assert _extract_json(json.dumps(expected)) == expected
    assert _extract_json("```json\n" + json.dumps(expected) + "\n```") == expected


def test_invalid_json_is_rejected():
    with pytest.raises(ValueError):
        _extract_json("No JSON returned")


@pytest.mark.asyncio
async def test_groq_success_validates_schema_and_reassigns_case_ids():
    criterion = "A valid email address is required."

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Authorization"] == "Bearer unit-test-key"
        body = json.loads(request.content)
        assert body["model"] == "openai/gpt-oss-20b"
        return httpx.Response(200, json=_groq_payload([_valid_case(criterion)]))

    transport = httpx.MockTransport(handler)
    request = GenerateRequest(
        user_story="As a user, I want to register an account.",
        acceptance_criteria=[criterion],
        generation_mode="groq",
    )
    settings = Settings(groq_api_key="unit-test-key")
    result = await generate_with_groq(request, settings, transport=transport)
    assert result.provider_used == "groq"
    assert result.model_used == "openai/gpt-oss-20b"
    assert result.test_cases[0].case_id == "TC-001"
    assert result.coverage.coverage_percent == 100.0


@pytest.mark.asyncio
async def test_untraceable_llm_case_is_rejected():
    def handler(_request: httpx.Request) -> httpx.Response:
        case = _valid_case("Invented acceptance criterion")
        return httpx.Response(200, json=_groq_payload([case]))

    request = GenerateRequest(
        user_story="As a user, I want to register an account.",
        acceptance_criteria=["A valid email address is required."],
    )
    with pytest.raises(ValueError, match="schema-valid"):
        await generate_with_groq(request, Settings(groq_api_key="unit-test-key"), transport=httpx.MockTransport(handler))


@pytest.mark.asyncio
async def test_provider_http_error_is_propagated_for_service_fallback():
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": {"message": "rate limited"}})

    request = GenerateRequest(
        user_story="As a user, I want to register an account.",
        acceptance_criteria=["A valid email address is required."],
    )
    with pytest.raises(httpx.HTTPStatusError):
        await generate_with_groq(request, Settings(groq_api_key="unit-test-key"), transport=httpx.MockTransport(handler))
