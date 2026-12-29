"""
FastAPI application for Hands-On Chatbot.
"""
import shutil
from pathlib import Path
from uuid import uuid4, UUID

from fastapi import UploadFile, File
from app.schemas.document import DocumentResponse
from app.schemas.search import SearchRequest, SearchResponse

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException, Depends
from sqlalchemy.orm import Session
from langchain_core.messages import HumanMessage, AIMessage


from app.schemas.chat import ChatRequest, ChatResponse

from app.db.database import get_db
from app.repositories.document_repository import (
    create_document,
    get_document
)
from app.repositories.chat_repository import (
    get_or_create_session,
    get_chat_history,
    save_message
)
from app.services.chat_service import ChatHandler
from app.core.config import HANDLER_CONFIG
from app.core.logging.setup import logger, setup_logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Application startup
    setup_logger()
    app.state.chat_handler = ChatHandler(config=HANDLER_CONFIG)

    yield

    # Application shutdown
    del app.state.chat_handler


app = FastAPI(
    title="Hands-On Chatbot API",
    description="Backend API for the Hands-On Chatbot application",
    version="1.0.0",
    lifespan=lifespan
)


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


@app.post("/v1/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    app_request: Request,
    db: Session = Depends(get_db)
) -> ChatResponse:

    chat_handler = app_request.app.state.chat_handler

    if chat_handler is None:
        raise HTTPException(
            status_code=503,
            detail="Chatbot is not available"
        )

    try:
        # Find the session or create it
        get_or_create_session(db, request.session_id)

        # Retrieve previous messages from PostgreSQL
        stored_messages = get_chat_history(db, request.session_id)

        # Convert database messages into LangChain messages
        chat_history = []

        for message in stored_messages:
            if message.role == "user":
                chat_history.append(
                    HumanMessage(content=message.content)
                )
            elif message.role == "assistant":
                chat_history.append(
                    AIMessage(content=message.content)
                )

        # Generate the response
        result = chat_handler.chat(
            prompt=request.message,
            chat_history=chat_history
        )

        answer = result["answer"].strip()

        # Save the new user message
        save_message(
            db=db,
            session_id=request.session_id,
            role="user",
            content=request.message
        )

        # Save the assistant response
        save_message(
            db=db,
            session_id=request.session_id,
            role="assistant",
            content=answer
        )

        return ChatResponse(
            answer=answer,
            citations=result["citations"]
        )

    except Exception:
        logger.exception("Error while processing chat request")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating the response"
        )

@app.post("/v1/documents", response_model=DocumentResponse)
def upload_document(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
) -> DocumentResponse:

    # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # Validate PDF signature
    if file.file.read(5) != b"%PDF-":
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    file.file.seek(0)

    # Generate a unique document ID
    document_id = uuid4()

    # Get the documents directory
    project_root = Path(__file__).resolve().parents[2]
    docs_dir = project_root / HANDLER_CONFIG["data"]["path"]
    docs_dir.mkdir(parents=True, exist_ok=True)

    # Create a unique filename
    filename = Path(file.filename).name
    saved_filename = f"{document_id}_{filename}"
    file_path = docs_dir / saved_filename

    try:
        # Save the uploaded PDF
        with file_path.open("wb") as destination:
            shutil.copyfileobj(file.file, destination)

        # Get the chatbot handler
        chat_handler = request.app.state.chat_handler

        if chat_handler is None:
            raise HTTPException(
                status_code=503,
                detail="Chatbot is not available."
            )

        # Ingest the document into FAISS
        chunk_count = chat_handler.ingest_document(
            file_path=str(file_path),
            document_id=str(document_id),
            filename=filename
        )

        logger.info(
            "Document %s ingested successfully with %d chunks.",
            filename,
            chunk_count
        )

        document = DocumentResponse(
            document_id=document_id,
            filename=filename,
            status="ingested",
            chunk_count=chunk_count
        )

        create_document(
            db=db,
            document_id=document_id,
            filename=filename,
            status="ingested",
            chunk_count=chunk_count
        )

        return document

    except HTTPException:
        file_path.unlink(missing_ok=True)
        raise

    except Exception:
        file_path.unlink(missing_ok=True)

        logger.exception("Error while ingesting document: %s", filename)

        raise HTTPException(
            status_code=500,
            detail="An error occurred while ingesting the document."
        )


@app.get(
    "/v1/documents/{document_id}",
    response_model=DocumentResponse
)
def get_document_endpoint(
    document_id: UUID,
    db: Session = Depends(get_db)
) -> DocumentResponse:

    document = get_document(db, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return DocumentResponse(
        document_id=UUID(document.id),
        filename=document.filename,
        status=document.status,
        chunk_count=document.chunk_count
    )

@app.post("/v1/search", response_model=SearchResponse)
def search_documents(
    request: SearchRequest,
    app_request: Request
) -> SearchResponse:

    chat_handler = app_request.app.state.chat_handler

    if chat_handler is None:
        raise HTTPException(
            status_code=503,
            detail="Chatbot is not available."
        )

    try:
        results = chat_handler.search(
            query=request.query,
            k=request.k
        )

        return SearchResponse(results=results)

    except Exception:
        logger.exception("Error while searching documents")
        raise HTTPException(
            status_code=500,
            detail="An error occurred while searching documents."
        )