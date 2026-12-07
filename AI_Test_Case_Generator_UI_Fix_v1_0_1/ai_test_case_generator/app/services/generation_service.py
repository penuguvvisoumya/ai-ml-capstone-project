from __future__ import annotations

import logging

from app.api.schemas import GenerateRequest, GenerateResponse, GenerationMode
from app.core.config import Settings
from app.services.groq_provider import generate_with_groq
from app.services.rule_generator import generate_rule_based

logger = logging.getLogger(__name__)


async def generate_test_cases(request: GenerateRequest, settings: Settings) -> GenerateResponse:
    if request.generation_mode == GenerationMode.rules:
        return generate_rule_based(request)

    if not settings.groq_api_key:
        if request.generation_mode == GenerationMode.auto:
            result = generate_rule_based(request)
            result.warnings.append("Groq API key is not configured; deterministic rule-based generation was used.")
            return result
        raise RuntimeError(
            "Groq mode was requested, but GROQ_API_KEY is not configured. Add your own key to the local .env file or choose rules mode."
        )

    if request.generation_mode == GenerationMode.groq:
        # Explicit Groq mode is strict: surface provider/API errors rather than
        # returning an LLM-looking response that was actually rules-generated.
        return await generate_with_groq(request, settings)

    try:
        return await generate_with_groq(request, settings)
    except Exception as exc:
        # Auto mode has a transparent, deterministic fallback. Do not log prompt
        # contents or secrets; only report the exception type.
        logger.warning("Groq generation failed in auto mode (%s); using rules fallback.", type(exc).__name__)
        result = generate_rule_based(request)
        result.warnings.append(
            f"Groq generation was unavailable ({type(exc).__name__}); deterministic rule-based cases were returned. Review before execution."
        )
        return result
