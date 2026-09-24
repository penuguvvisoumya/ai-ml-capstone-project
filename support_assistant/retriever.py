from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
CHROMA_DIR = BASE_DIR / "chroma_db"

MODEL_NAME = "all-MiniLM-L6-v2"

client = chromadb.PersistentClient(path=str(CHROMA_DIR))

collection = client.get_collection(
    name="zepto_policies"
)

model = SentenceTransformer(MODEL_NAME)


def retrieve(query: str, top_k: int = 3):
    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
    )

    retrieved = []

    for i, document_id in enumerate(results["ids"][0]):
        retrieved.append(
            {
                "id": document_id,
                "text": results["documents"][0][i],
                "distance": results["distances"][0][i],
            }
        )

    return retrieved

if __name__ == "__main__":
    results = retrieve("How long can I report a damaged grocery item?")

    for result in results:
        print(result["id"], result["distance"])