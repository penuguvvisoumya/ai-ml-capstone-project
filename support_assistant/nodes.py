from .state import SupportState
from .retriever import retrieve
from .config import MOCK_LLM
from .llm import classify_with_llm
from .llm import answer_with_llm
from .llm import direct_answer_with_llm


POLICY_KEYWORDS = [
    "delivery",
    "return",
    "refund",
    "membership",
    "tracking",
    "cancel",
    "gift card",
    "support hours",
]


def classify_intent(state: SupportState) -> SupportState:
    query = state["query"]

    if MOCK_LLM:
        query_lower = query.lower()

        if any(keyword in query_lower for keyword in POLICY_KEYWORDS):
            intent = "policy_question"
        else:
            intent = "general_question"
    else:
        intent = classify_with_llm(query)

    return {"intent": intent}

def retrieve_and_answer(state: SupportState) -> SupportState:
    query = state["query"]

    retrieved_chunks = retrieve(query, top_k=3)

    if MOCK_LLM:
        top_chunk_snippet = retrieved_chunks[0]["text"][:200]
        answer = f"Based on the retrieved context: {top_chunk_snippet}"
        sources = [chunk["id"] for chunk in retrieved_chunks]
        confidence = 1.0
    else:
        llm_response = answer_with_llm(query, retrieved_chunks)
        answer = llm_response.answer
        sources = llm_response.sources
        confidence = llm_response.confidence

    return {
        "retrieved_chunks": retrieved_chunks,
        "answer": answer,
        "sources": sources,
        "confidence": confidence,
    }

def direct_answer(state: SupportState) -> SupportState:
    query = state["query"]

    if MOCK_LLM:
        answer = "I can only answer questions about Zepto policies right now."
        sources = []
        confidence = 1.0
    else:
        llm_response = direct_answer_with_llm(query)
        answer = llm_response.answer
        sources = llm_response.sources
        confidence = llm_response.confidence

    return {
        "answer": answer,
        "sources": sources,
        "confidence": confidence,
    }