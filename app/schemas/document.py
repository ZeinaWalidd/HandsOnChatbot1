from pydantic import BaseModel, Field
from uuid import UUID

class DocumentResponse(BaseModel):
    """Schema for document metadata responses."""

    document_id: UUID
    filename: str
    status: str
    chunk_count: int