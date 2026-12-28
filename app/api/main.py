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

from fastapi import FastAPI, Request, HTTPException
from app.schemas.chat import ChatRequest, ChatResponse

from app.services.chat_service import ChatHandler
from app.core.config import HANDLER_CONFIG
from app.core.logging.setup import logger, setup_logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Application startup
    setup_logger()
    app.state.chat_handler = ChatHandler(config=HANDLER_CONFIG)
    app.state.chat_sessions = {}
    app.state.documents = {}

    yield

    # Application shutdown
    del app.state.chat_handler
    del app.state.chat_sessions
    del app.state.documents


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
def chat(request: ChatRequest, app_request: Request) -> ChatResponse:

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
        result = chat_handler.chat(
            prompt=request.message,
            chat_history=chat_history
        )

        
        return ChatResponse(
            answer=result["answer"].strip(),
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
    file: UploadFile = File(...)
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

        request.app.state.documents[document_id] = document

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
def get_document(document_id: UUID, request: Request) -> DocumentResponse:

    document = request.app.state.documents.get(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return document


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