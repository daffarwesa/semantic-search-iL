import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
COLLECTION_NAME = "tech_knowledge"

app = FastAPI(
    title="Semantic Search & Vector Database API",
    description="REST API untuk Semantic Search menggunakan FastAPI, SentenceTransformers, dan Qdrant.",
)
model = SentenceTransformer(MODEL_NAME)
VECTOR_SIZE = model.get_sentence_embedding_dimension()
qdrant = QdrantClient(path=str(BASE_DIR / "qdrant_data"))


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, examples=["framework python untuk membuat server API"])
    top_k: int = Field(default=3, ge=1, le=20, examples=[3])


@app.get("/health")
def health_check():
    return {
        "status": "OK",
        "model": MODEL_NAME,
        "vector_size": VECTOR_SIZE,
        "collection": COLLECTION_NAME,
    }


@app.post("/index")
def index_dataset():
    data_path = BASE_DIR / "data.json"
    if not data_path.exists():
        raise HTTPException(status_code=404, detail="File data.json tidak ditemukan.")

    with data_path.open("r", encoding="utf-8") as file:
        documents = json.load(file)

    texts = [document["text"] for document in documents]
    embeddings = model.encode(texts)
    points = [
        PointStruct(
            id=index,
            vector=embedding.tolist(),
            payload={"text": document["text"], "category": document["category"]},
        )
        for index, (document, embedding) in enumerate(zip(documents, embeddings), start=1)
    ]

    if qdrant.collection_exists(collection_name=COLLECTION_NAME):
        qdrant.delete_collection(collection_name=COLLECTION_NAME)
    qdrant.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )
    qdrant.upsert(collection_name=COLLECTION_NAME, points=points)

    return {
        "status": "success",
        "message": f"Berhasil melakukan indexing {len(points)} data ke Qdrant.",
        "collection": COLLECTION_NAME,
    }


@app.post("/search")
def semantic_search(request: SearchRequest):
    if not qdrant.collection_exists(collection_name=COLLECTION_NAME):
        raise HTTPException(
            status_code=400,
            detail="Collection belum dibuat. Jalankan endpoint POST /index terlebih dahulu.",
        )

    query_vector = model.encode(request.query).tolist()
    search_result = qdrant.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=request.top_k,
    )
    results = [
        {
            "text": hit.payload["text"],
            "category": hit.payload["category"],
            "score": round(hit.score, 4),
        }
        for hit in search_result.points
    ]
    return {"query": request.query, "top_k": request.top_k, "results": results}
