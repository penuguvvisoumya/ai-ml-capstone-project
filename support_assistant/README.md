# Support Assistant

## Architecture

The support assistant is a Retrieval-Augmented Generation (RAG) application for answering questions about Zepto policies.

The main data flow is:

`Documents -> Embeddings -> ChromaDB -> Retrieval -> LangGraph -> Answer`

### Components

* `ingest.py` loads the eight policy documents, generates embeddings using `all-MiniLM-L6-v2`, and stores them in ChromaDB.
* `retriever.py` embeds a user query and retrieves the top three most similar policy documents.
* `state.py` defines the LangGraph state using `TypedDict`.
* `nodes.py` contains the `classify_intent`, `retrieve_and_answer`, and `direct_answer` nodes.
* `graph.py` defines the LangGraph `StateGraph` and conditional routing.
* `prompts.py` contains the structured policy prompt.
* `models.py` defines the Pydantic request and response schemas.
* `main.py` exposes the FastAPI `/ask` endpoint.
* `llm.py` contains the optional Groq LLM integration.
* `config.py` controls `MOCK_LLM`.

### MOCK_LLM

When `MOCK_LLM` is unset or set to `1`, the application uses deterministic mock behavior and does not call an external LLM.

Policy questions still use embedding-based retrieval from ChromaDB.

When `MOCK_LLM=0`, the optional Groq LLM is used for intent classification and answer generation. The final response is validated using the Pydantic response schema.

## Setup

From the project root, activate the Python virtual environment and install the project dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

The application uses `MOCK_LLM` by default, so no API key is required for the graded baseline.

## Run ingestion

Run the ingestion script once to create the local ChromaDB collection:

```powershell
python -m support_assistant.ingest
```

This loads all eight policy documents, creates their embeddings, and stores them in ChromaDB.

## Run the API

Start the FastAPI application with:

```powershell
uvicorn support_assistant.main:app --host 0.0.0.0 --port 7860
```

The interactive API documentation is available at:

```text
http://127.0.0.1:7860/docs
```

## Example API calls

### Policy question

```json
{
  "query": "What is the return policy for grocery items?"
}
```

This question is classified as a policy question and uses ChromaDB retrieval.

### General question

```json
{
  "query": "What is the capital of France?"
}
```

This question is classified as a general question and uses the deterministic canned response in mock mode.

## Docker

Build the Docker image:

```powershell
docker build -t zepto-support-assistant .
```

Run the container:

```powershell
docker run -d --name zepto-support -p 127.0.0.1:7860:7860 zepto-support-assistant
```

The API documentation can then be accessed at:

```text
http://127.0.0.1:7860/docs
```

## Test Results

The application was tested in the default `MOCK_LLM=1` mode.

### Policy question

Request:

```json
{
  "query": "What is the return policy for grocery items?"
}
```

Response:

```json
{
  "answer": "Based on the retrieved context: Grocery and perishable items may be reported for a return within 24 hours of delivery if damaged, spoiled, or incorrect; non-perishable packaged items may be returned within 7 days of delivery in unop",
  "sources": [
    "doc_02",
    "doc_06",
    "doc_01"
  ],
  "confidence": 1.0
}
```

The question was classified as a policy question and routed through ChromaDB retrieval. Three document IDs were returned as the retrieved sources.

### General question

Request:

```json
{
  "query": "What is the capital of France?"
}
```

Response:

```json
{
  "answer": "I can only answer questions about Zepto policies right now.",
  "sources": [],
  "confidence": 1.0
}
```

The question was classified as a general question and routed directly to the deterministic canned response without retrieval.

### Docker verification

The Docker image was successfully built as `zepto-support-assistant`.

The container was started on local port `7860`.

Both the policy-question and general-question API paths were successfully tested through the running Docker container.
