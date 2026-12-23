
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from app.database.session import initialize_database
from app.routes.search import router as search_router
from app.routes.stream import router as stream_router
from app.routes.business_intelligence import (
    router as business_intelligence_router,
)

app = FastAPI(
    title="Hybrid RAG Search Engine",
    description="Hybrid document search and business intelligence platform",
    version="1.1.0",
)

frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")

allowed_origins = [
    origin.strip()
    for origin in frontend_url.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    initialize_database()


@app.middleware("http")
async def add_utf8_charset(request, call_next):
    response = await call_next(request)

    content_type = response.headers.get("content-type", "")

    if content_type.startswith("application/json"):
        response.headers["content-type"] = (
            "application/json; charset=utf-8"
        )

    return response


@app.get("/")
def home():
    return {"message": "Hybrid RAG Search Engine is running!"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/evaluation")
def get_evaluation_results():
    evaluation_file = (
        Path(__file__).resolve().parent.parent
        / "evaluation_reports"
        / "retrieval_comparison.json"
    )

    if not evaluation_file.exists():
        raise HTTPException(
            status_code=404,
            detail="Evaluation results file not found",
        )

    try:
        with open(evaluation_file, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Evaluation results file contains invalid JSON",
        )


app.include_router(search_router, prefix="/api", tags=["Search"])
app.include_router(stream_router, prefix="/api", tags=["Streaming"])
app.include_router(
    business_intelligence_router,
    prefix="/api/business-intelligence",
    tags=["Business Intelligence"],
)
