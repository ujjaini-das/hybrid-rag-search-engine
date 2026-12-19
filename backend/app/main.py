
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.search import router as search_router
from app.routes.stream import router as stream_router

app = FastAPI(
    title="Hybrid RAG Search Engine",
    description="AI-powered hybrid document search and question answering",
    version="1.0.0"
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
    allow_headers=["*"]
)


@app.middleware("http")
async def add_utf8_charset(request, call_next):
    response = await call_next(request)

    content_type = response.headers.get("content-type", "")

    if content_type.startswith("application/json"):
        response.headers["content-type"] = "application/json; charset=utf-8"

    return response


@app.get("/")
def home():
    return {"message": "Hybrid RAG Search Engine is running!"}


@app.get("/health")
def health():
    return {"status": "healthy"}


app.include_router(search_router, prefix="/api", tags=["Search"])
app.include_router(stream_router, prefix="/api", tags=["Streaming"])
