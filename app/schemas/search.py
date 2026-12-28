from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    """Schema for document search requests."""

    query: str = Field(min_length=1)
    k: int = Field(default=3, ge=1, le=20)


class RetrievedChunk(BaseModel):
    """Schema representing a retrieved document chunk."""

    content: str
    document_id: str
    filename: str
    page: int | None = None
    score: float | None = None


class SearchResponse(BaseModel):
    """Schema for document search responses."""

    results: list[RetrievedChunk]