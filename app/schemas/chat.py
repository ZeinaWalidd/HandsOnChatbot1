from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    """Schema for incoming chat requests."""

    session_id: str = Field(
        min_length=1,
        description="Unique identifier for the conversation"
    )

    message: str = Field(
        min_length=1,
        description="User's message"
    )

    @field_validator("session_id", "message")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field cannot contain only whitespace")

        return value


class Citation(BaseModel):
    """Schema representing a source used to generate an answer."""

    document_id: str
    filename: str
    page: int | None = None


class ChatResponse(BaseModel):
    """Schema for chatbot responses."""

    answer: str
    citations: list[Citation]