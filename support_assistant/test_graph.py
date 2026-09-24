from .graph import graph


# Test 1: policy question
policy_result = graph.invoke(
    {
        "query": "What is the refund policy for damaged items?"
    }
)

print("POLICY QUESTION")
print("Intent:", policy_result["intent"])
print("Answer:", policy_result["answer"])
print("Sources:", policy_result["sources"])
print("Confidence:", policy_result["confidence"])


print("\n" + "=" * 50 + "\n")


# Test 2: general question
general_result = graph.invoke(
    {
        "query": "What should I cook for dinner?"
    }
)

print("GENERAL QUESTION")
print("Intent:", general_result["intent"])
print("Answer:", general_result["answer"])
print("Sources:", general_result["sources"])
print("Confidence:", general_result["confidence"])