from models import AskRequest, AskResponse


request = AskRequest(
    query="What is the refund policy?"
)

response = AskResponse(
    answer="Refunds are processed according to the policy.",
    sources=["doc_02"],
    confidence=1.0,
)

print("Request:", request.model_dump())
print("Response:", response.model_dump())