from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import app

client = TestClient(app)


def test_home_page_is_available():
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Test Case Generator" in response.text
    assert "/docs" in response.text


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert "llm_configured" in response.json()
    assert "api_key" not in response.json()


def test_generate_endpoint_returns_structured_test_cases():
    payload = {
        "feature_name": "Password reset",
        "user_story": "As a user, I want to reset my password so that I can regain account access.",
        "acceptance_criteria": [
            "A registered email address is required.",
            "The reset request must not reveal whether an email is registered.",
        ],
        "generation_mode": "rules",
    }
    response = client.post("/api/v1/generate", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["provider_used"] == "rules"
    assert len(body["test_cases"]) >= 4
    assert body["coverage"]["coverage_percent"] == 100.0
    assert all(case["steps"] and case["expected_result"] for case in body["test_cases"])


def test_invalid_story_is_rejected():
    response = client.post("/api/v1/generate", json={"user_story": "too short"})
    assert response.status_code == 422


def test_extra_fields_are_rejected():
    response = client.post(
        "/api/v1/generate",
        json={"user_story": "As a user, I want to search items in the catalogue.", "unknown": "not allowed"},
    )
    assert response.status_code == 422


def test_groq_mode_without_api_key_returns_service_unavailable(monkeypatch):
    import app.main as main_module
    monkeypatch.setattr(main_module, "settings", Settings(groq_api_key=None))
    response = client.post(
        "/api/v1/generate",
        json={
            "user_story": "As a user, I want to reset my password so that I can access my account.",
            "acceptance_criteria": ["A valid email address is required."],
            "generation_mode": "groq",
        },
    )
    assert response.status_code == 503
    assert "GROQ_API_KEY" in response.json()["detail"]


def test_auto_mode_uses_rules_when_key_is_not_configured(monkeypatch):
    import app.main as main_module
    monkeypatch.setattr(main_module, "settings", Settings(groq_api_key=None))
    response = client.post(
        "/api/v1/generate",
        json={
            "user_story": "As a user, I want to reset my password so that I can access my account.",
            "acceptance_criteria": ["A valid email address is required."],
            "generation_mode": "auto",
        },
    )
    assert response.status_code == 200
    assert response.json()["provider_used"] == "rules"
    assert any("not configured" in warning for warning in response.json()["warnings"])


def test_groq_mode_does_not_silently_fallback_when_provider_fails(monkeypatch):
    import app.main as main_module

    async def failing_provider(_request, _settings):
        raise ValueError("provider unavailable")

    monkeypatch.setattr(main_module, "settings", Settings(groq_api_key="configured-test-key"))
    monkeypatch.setattr("app.services.generation_service.generate_with_groq", failing_provider)
    response = client.post(
        "/api/v1/generate",
        json={
            "user_story": "As a user, I want to reset my password so that I can access my account.",
            "acceptance_criteria": ["A valid email address is required."],
            "generation_mode": "groq",
        },
    )
    assert response.status_code == 502
    assert response.json()["detail"].startswith("Test generation failed")


def test_auto_mode_falls_back_with_explicit_warning_when_provider_fails(monkeypatch):
    import app.main as main_module

    async def failing_provider(_request, _settings):
        raise RuntimeError("provider unavailable")

    monkeypatch.setattr(main_module, "settings", Settings(groq_api_key="configured-test-key"))
    monkeypatch.setattr("app.services.generation_service.generate_with_groq", failing_provider)
    response = client.post(
        "/api/v1/generate",
        json={
            "user_story": "As a user, I want to reset my password so that I can access my account.",
            "acceptance_criteria": ["A valid email address is required."],
            "generation_mode": "auto",
        },
    )
    assert response.status_code == 200
    assert response.json()["provider_used"] == "rules"
    assert any("Groq generation was unavailable" in warning for warning in response.json()["warnings"])


def test_generate_button_cannot_trigger_native_form_navigation():
    """The Generate button must use fetch, not a browser page reload."""
    response = client.get("/")
    html = response.text
    assert response.status_code == 200
    assert '<button type="button" id="generate">' in html
    assert "$('generate').addEventListener('click',generateTestCases)" in html
    assert "event.preventDefault();generateTestCases();" in html
    assert "generation_mode:selectedMode" in html
    assert "sessionStorage.setItem(MODE_STORAGE_KEY,selectedMode)" in html


def test_mode_selection_is_restored_after_a_page_refresh():
    response = client.get("/")
    assert "sessionStorage.getItem(MODE_STORAGE_KEY)" in response.text
    assert "allowedModes.has(savedMode)" in response.text


def test_home_page_preserves_javascript_escape_sequences():
    """The Python HTML template must not turn JS escapes into raw line breaks."""
    html = client.get("/").text
    assert r"create an account.\nThe system" in html
    assert r"split(/\r?\n/)" in html
    assert r"rows.join('\n')" in html
