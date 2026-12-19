
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.llm.streaming_rag import stream_rag_answer

router = APIRouter()


class StreamRequest(BaseModel):
    query: str


@router.post("/search/stream")
def stream_search(request: StreamRequest):

    if not request.query.strip():
        return {
            "error": "Query cannot be empty"
        }

    return StreamingResponse(
        stream_rag_answer(request.query),
        media_type="text/plain"
    )
