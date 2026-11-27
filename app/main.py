import os

from typing import List, Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from rag import answer_question


app = FastAPI(
    title="DevDocs AI",
    description="Developer Documentation RAG Assistant",
    version="1.0.0"
)


# CORS configuration
origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    os.getenv(
        "FRONTEND_URL",
        "https://YOUR_USERNAME.github.io"
    )
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Conversation message schema
class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


# API request schema
class QuestionRequest(BaseModel):
    question: str
    history: List[ChatMessage] = Field(default_factory=list)


@app.get("/")
def root():
    return {
        "message": "DevDocs AI API is running"
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):

    history = [
        message.model_dump()
        for message in request.history
    ]

    result = answer_question(
        request.question,
        history
    )
    print("=== /ask RESPONSE ===")
    print(result["answer"])

    return result
