from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# Project paths
BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"
CHROMA_DIR = BASE_DIR / "chroma_db"

# Embedding model
MODEL_NAME = "all-MiniLM-L6-v2"

# ChromaDB
client = chromadb.PersistentClient(path=str(CHROMA_DIR))

collection = client.get_or_create_collection(
    name="zepto_policies",
    configuration={"hnsw": {"space": "cosine"}},
)

model = SentenceTransformer(MODEL_NAME)

# Load policy documents
documents = []
document_ids = []

for file_path in sorted(DOCS_DIR.glob("doc_*.txt")):
    documents.append(file_path.read_text(encoding="utf-8"))
    document_ids.append(file_path.stem)

print("Documents loaded:", len(documents))
print("Document IDs:", document_ids)

# Generate embeddings
embeddings = model.encode(documents).tolist()

print("Embeddings generated:", len(embeddings))
print("Embedding size:", len(embeddings[0]))

# Store documents and embeddings in ChromaDB
collection.upsert(
    ids=document_ids,
    documents=documents,
    embeddings=embeddings,
)

print("Documents stored in ChromaDB:", collection.count())