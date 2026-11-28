from pathlib import Path
import re
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings


import os

DB_PATH = Path(
    os.getenv(
        "CHROMA_DB_PATH",
        "/content/drive/MyDrive/DevDocs-RAG/vector_db_v4"
    )
)

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

vectorstore = Chroma(
    persist_directory=str(DB_PATH),
    collection_name="devdocs",
    embedding_function=embeddings
)


TECHNOLOGIES = {
    "javascript": ["javascript", "js"],
    "node": ["node.js", "nodejs"],
    "express": ["express", "express.js"],
    "react": ["react"],
    "typescript": ["typescript", "ts"],
    "mongodb": ["mongodb", "mongo db"],
    "mongoose": ["mongoose"],
    "python": ["python"],
    "fastapi": ["fastapi"]
}


def detect_technologies(question):

    text = question.lower()

    patterns = {
        "javascript": [
            r"\bjavascript\b",
            r"\becmascript\b"
        ],
        "node": [
            r"\bnode\.js\b",
            r"\bnodejs\b"
        ],
        "express": [
            r"\bexpress(?:\.js)?\b"
        ],
        "react": [
            r"\breact\b"
        ],
        "typescript": [
            r"\btypescript\b"
        ],
        "python": [
            r"\bpython\b"
        ],
        "fastapi": [
            r"\bfastapi\b"
        ],
        "mongodb": [
            r"\bmongodb\b",
            r"\bmongo\s*db\b"
        ],
        "mongoose": [
            r"\bmongoose\b"
        ]
    }

    detected = []

    for technology, keywords in patterns.items():

        if any(re.search(pattern, text) for pattern in keywords):
            detected.append(technology)

    return detected


def rewrite_query(question, technologies):

    retrieval_query = question
    text = question.lower()

    # FastAPI query expansion
    if "fastapi" in technologies:

        endpoint_keywords = [
            "endpoint",
            "get route",
            "path operation",
            "get request"
        ]

        if any(keyword in text for keyword in endpoint_keywords):

            retrieval_query += (
                " FastAPI define path operation function "
                "and app instance"
            )

    return retrieval_query


def retrieve(question, k=12, candidate_k=5):

    technologies = detect_technologies(question)

    # Rewrite the query for better retrieval
    retrieval_query = rewrite_query(
        question,
        technologies
    )

    # If no technology is detected, use normal retrieval
    if not technologies:

        return vectorstore.similarity_search(
            retrieval_query,
            k=k
        )

    candidates = {}

    # Retrieve candidates separately for each technology
    for technology in technologies:

        results = vectorstore.similarity_search_with_score(
            retrieval_query,
            k=candidate_k,
            filter={"technology": technology}
        )

        for doc, distance in results:

            doc_id = doc.id

            if doc_id not in candidates:
                candidates[doc_id] = (doc, distance)

    # Sort all candidates by distance (lowest first)
    ranked_results = sorted(
        candidates.values(),
        key=lambda item: item[1]
    )

    # Return the top k documents
    return [
        doc for doc, distance in ranked_results[:k]
    ]
