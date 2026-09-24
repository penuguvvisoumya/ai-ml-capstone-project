import os
from .models import AskResponse

from groq import Groq

from .config import GROQ_API_KEY, GROQ_MODEL
import json

from .prompts import POLICY_PROMPT


def get_groq_client() -> Groq:
    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is required when MOCK_LLM=0."
        )

    return Groq(api_key=os.environ["GROQ_API_KEY"])

def classify_with_llm(query: str) -> str:
    client = get_groq_client()

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Classify the customer query as exactly one of: "
                    "policy_question or general_question. "
                    "Return only the classification."
                ),
            },
            {
                "role": "user",
                "content": query,
            },
        ],
        temperature=0,
    )

    return response.choices[0].message.content.strip()

def validate_llm_response(raw_data: dict) -> AskResponse:
    return AskResponse.model_validate(raw_data)

def call_with_validation_retry(client, messages: list[dict]) -> AskResponse:
    last_error = None

    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=messages,
                temperature=0,
                response_format={"type": "json_object"},
            )

            raw_data = json.loads(
                response.choices[0].message.content
            )

            return validate_llm_response(raw_data)

        except Exception as error:
            last_error = error

            if attempt < 2:
                messages.append(
                    {
                        "role": "user",
                        "content": (
                            "The previous response did not match the required "
                            "schema. Return valid JSON with exactly these fields: "
                            "answer (string), sources (list of strings), "
                            "confidence (number between 0 and 1). "
                            f"Validation error: {error}"
                        ),
                    }
                )

    return AskResponse(
        answer=f"LLM output validation failed after 3 attempts: {last_error}",
        sources=[],
        confidence=0.0,
    )

def answer_with_llm(query: str, retrieved_chunks: list[dict]) -> AskResponse:
    client = get_groq_client()

    context = "\n\n".join(
        f"[{chunk['id']}]\n{chunk['text']}"
        for chunk in retrieved_chunks
    )

    prompt = POLICY_PROMPT.format(context=context)

    messages = [
        {
            "role": "system",
            "content": prompt,
        },
        {
            "role": "user",
            "content": query,
        },
    ]

    return call_with_validation_retry(client, messages)

def direct_answer_with_llm(query: str) -> AskResponse:
    client = get_groq_client()

    messages = [
        {
            "role": "system",
            "content": (
                "You are a Zepto customer support assistant. "
                "The user asked a question that is outside the supported "
                "Zepto policy topics. Answer briefly and clearly. "
                "Return valid JSON with exactly these fields: "
                "answer (string), sources (list of strings), "
                "confidence (number between 0 and 1). "
                "Do not retrieve or invent policy information."
            ),
        },
        {
            "role": "user",
            "content": query,
        },
    ]

    return call_with_validation_retry(client, messages)