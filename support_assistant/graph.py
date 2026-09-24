from langgraph.graph import END, START, StateGraph

from .nodes import classify_intent, direct_answer, retrieve_and_answer
from .state import SupportState


def route_after_classification(state: SupportState) -> str:
    if state["intent"] == "policy_question":
        return "retrieve_and_answer"

    return "direct_answer"


builder = StateGraph(SupportState)

# Add the three required nodes
builder.add_node("classify_intent", classify_intent)
builder.add_node("retrieve_and_answer", retrieve_and_answer)
builder.add_node("direct_answer", direct_answer)

# Start with intent classification
builder.add_edge(START, "classify_intent")

# Route based on the classified intent
builder.add_conditional_edges(
    "classify_intent",
    route_after_classification,
    {
        "retrieve_and_answer": "retrieve_and_answer",
        "direct_answer": "direct_answer",
    },
)

# Both branches finish the graph
builder.add_edge("retrieve_and_answer", END)
builder.add_edge("direct_answer", END)

graph = builder.compile()