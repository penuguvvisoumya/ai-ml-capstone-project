import pytest

from app.services.groq_provider import _extract_json


def test_extract_json_from_plain_response():
    assert _extract_json('{"test_cases": [], "assumptions": [], "warnings": []}') == {
        "test_cases": [], "assumptions": [], "warnings": []
    }


def test_extract_json_from_markdown_fence():
    parsed = _extract_json('```json\n{"test_cases": []}\n```')
    assert parsed == {"test_cases": []}


def test_invalid_json_is_rejected():
    with pytest.raises(ValueError):
        _extract_json("No JSON returned")
