from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
CHROMA_DIR = BASE_DIR / "chroma_db"

MODEL_NAME = "all-MiniLM-L6-v2"

# Connect to the existing ChromaDB
client = chromadb.PersistentClient(path=str(CHROMA_DIR))

collection = client.get_collection(
    name="zepto_policies"
)

# Load the same embedding model
model = SentenceTransformer(MODEL_NAME)

# Test question
query = "How long can I report a damaged grocery item?"

# Convert the question into a 384-dimensional vector
query_embedding = model.encode(query).tolist()

# Retrieve the 3 most similar documents
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=3,
)

print("Query:", query)
print("\nRetrieved documents:")

for i, document_id in enumerate(results["ids"][0]):
    print(f"\nRank {i + 1}: {document_id}")
    print("Distance:", results["distances"][0][i])
    print("Text:", results["documents"][0][i][:200])