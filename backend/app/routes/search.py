
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.cache.cached_rag import cached_answer_question

router = APIRouter()


class SearchRequest(BaseModel):
    query: str


@router.post("/search")
def search(request: SearchRequest):

    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )

    try:
        result = cached_answer_question(request.query)
        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

