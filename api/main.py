"""
FastAPI application for Hands-On Chatbot.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel, Field, field_validator


from core import ChatHandler
from config.base import HANDLER_CONFIG
from logger.setup import logger, setup_logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Application startup
    setup_logger()
    app.state.chat_handler = ChatHandler(config=HANDLER_CONFIG)
    app.state.chat_sessions = {}

    yield

    # Application shutdown
    del app.state.chat_handler
    del app.state.chat_sessions


app = FastAPI(
    title="Hands-On Chatbot API",
    description="Backend API for the Hands-On Chatbot application",
    version="1.0.0",
    lifespan=lifespan
)


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)

    @field_validator("session_id", "message")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field cannot contain only whitespace")

        return value


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/ready")
def readiness_check(request: Request):

    chat_handler = request.app.state.chat_handler

    if chat_handler is None:
        raise HTTPException(
            status_code=503,
            detail="Chatbot is not initialized"
        )

    return {
        "status": "ready",
        "chatbot": "initialized"
    }


@app.post("/chat")
def chat(request: ChatRequest, app_request: Request):

    chat_handler = app_request.app.state.chat_handler

    if chat_handler is None:
        raise HTTPException(
            status_code=503,
            detail="Chatbot is not available"
        )

    chat_history = app_request.app.state.chat_sessions.setdefault(
        request.session_id, []
    )

    try:
        answer = chat_handler.chat(
            prompt=request.message,
            chat_history=chat_history
        )

        return {"answer": answer.strip()}

    except Exception:
        logger.exception("Error while processing chat request")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating the response"
        )