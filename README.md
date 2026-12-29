# Hands-On Chatbot

A Retrieval-Augmented Generation (RAG) chatbot that answers questions using information retrieved exclusively from uploaded PDF documents.

The application uses a locally hosted Gemma 2 2B language model, FAISS for vector search, HuggingFace Sentence Transformers for embeddings, FastAPI for the backend, Streamlit for the frontend, and PostgreSQL for relational data persistence.

## Features

- PDF document ingestion and processing.
- Document chunking and embedding generation.
- Semantic search using FAISS.
- Locally hosted Gemma 2 2B language model.
- PDF-grounded question answering.
- Conversation history and session persistence using PostgreSQL.
- Structured responses with document citations.
- REST API built with FastAPI.
- Interactive Streamlit frontend.
- Retrieval evaluation script.
- Docker Compose deployment.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | FastAPI |
| Frontend | Streamlit |
| Language Model | Gemma 2 2B Instruct |
| LLM Runtime | llama.cpp |
| Embeddings | Sentence Transformers |
| Vector Store | FAISS |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| API Validation | Pydantic |
| Testing | Pytest |
| Containerization | Docker and Docker Compose |

## Project Structure

```text
HandsOnChatbot/
│
├── app/
│   ├── api/
│   ├── clients/
│   ├── core/
│   ├── db/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── tests/
│
├── config/
│   └── config.yaml
│
├── data/
│   └── docs/
│
├── models/
│   ├── embedding/
│   └── llm/
│
├── frontend/
│   └── ui.py
│
├── evaluation/
│   ├── questions.json
│   ├── report.json
│   └── run_evaluation.py
│
├── scripts/
│   ├── data.sh
│   ├── models.sh
│   ├── setup_venv.sh
│   └── start.sh
│
├── migrations/
│   ├── versions/
│   ├── env.py
│   ├── README
│   └── script.py.mako
│
├── docker-wheels/
├── alembic.ini
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── README.md
└── .gitignore
```

## Getting Started

### Prerequisites

For local execution:

- Python 3.12
- Git
- PostgreSQL 16
- Required system build dependencies for llama.cpp

For Docker deployment:

- Docker
- Docker Compose
- Sufficient disk space for the language model and embedding model
- CPU-only PyTorch wheel files in `docker-wheels/`

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd HandsOnChatbot
```

### 2. Download the PDF Documents

Run:

```bash
bash scripts/data.sh ./data
```

This downloads the Stanford Machine Learning lecture PDFs into:

```text
data/docs/
```

### 3. Download the Models

Run:

```bash
bash scripts/models.sh ./models
```

The script downloads:

- Sentence Transformers embedding model: `paraphrase-distilroberta-base-v1`
- Gemma 2 language model.

When prompted, select:

```text
1. gemma-2-2b-it-Q5_K_M.gguf
```

The project is configured to use Gemma 2 2B.

The resulting model directories are:

```text
models/
├── embedding/
│   └── sentence-transformers/
│       └── paraphrase-distilroberta-base-v1/
│
└── llm/
    └── gemma-2-2b-it-Q5_K_M.gguf
```

### 4. Set Up the Python Environment

Run:

```bash
bash scripts/setup_venv.sh
```

Activate the environment:

```bash
source venv/bin/activate
```

This creates a Python 3.12 virtual environment and installs dependencies from `requirements.txt`.

### 5. Configure Environment Variables

Create a `.env` file in the project root.

Example:

```env
POSTGRES_DB=chatbot_db
POSTGRES_USER=chatbot_user
POSTGRES_PASSWORD=your_password

DATABASE_URL=postgresql+psycopg://chatbot_user:your_password@db:5432/chatbot_db
```

For Docker Compose, use `db` as the database hostname.

For local execution outside Docker, use `localhost` instead:

```text
postgresql+psycopg://chatbot_user:your_password@localhost:5432/chatbot_db
```

**Important:** Never commit `.env` to Git. It contains sensitive configuration.

## Running the Application

### Option 1: Docker Compose (Recommended)

Build and start all services:

```bash
docker compose up -d --build
```

Check the running containers:

```bash
docker compose ps
```

The application consists of three services:

| Service | Description | Port |
|---|---|---|
| API | FastAPI backend | 8000 |
| Frontend | Streamlit interface | 8501 |
| Database | PostgreSQL | 5432 |

Access the application:

- Frontend: http://localhost:8501
- API: http://localhost:8000
- API documentation: http://localhost:8000/docs

Check API health:

```bash
curl http://localhost:8000/health
```

Check application readiness:

```bash
curl http://localhost:8000/ready
```

View API logs:

```bash
docker compose logs -f api
```

View all service logs:

```bash
docker compose logs -f
```

Stop the application:

```bash
docker compose down
```

To stop the application without deleting the PostgreSQL data volume, use the command above.

### Option 2: Local Execution

Activate the virtual environment:

```bash
source venv/bin/activate
```

Make sure PostgreSQL is running and that `DATABASE_URL` points to your local database using `localhost`.

Start the API in the first terminal:

```bash
uvicorn app.api.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal:

```bash
./scripts/start.sh
```

Access:

- Frontend: http://localhost:8501
- API: http://localhost:8000
- Swagger documentation: http://localhost:8000/docs

## API Endpoints

The backend exposes the following REST endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks whether the API process is running. |
| GET | `/ready` | Checks whether the chatbot has initialized. |
| POST | `/v1/documents` | Uploads and ingests a PDF document. |
| GET | `/v1/documents/{document_id}` | Retrieves document metadata. |
| POST | `/v1/search` | Searches for relevant document chunks. |
| POST | `/v1/chat` | Sends a question to the chatbot. |

### Chat Request

```json
{
    "session_id": "session-123",
    "message": "What is machine learning?"
}
```

### Chat Response

```json
{
    "answer": "Machine learning is a field of computer science...",
    "citations": [
        {
            "document_id": "document-id",
            "filename": "MachineLearning-Lecture01.pdf",
            "page": 4
        }
    ]
}
```

### Document Upload

The document ingestion endpoint accepts PDF files using multipart form data.

Example:

```bash
curl -X POST http://localhost:8000/v1/documents \
  -F "file=@document.pdf"
```

The response includes:

- Document ID
- Filename
- Ingestion status
- Number of generated chunks

Only valid PDF files are accepted.

### Document Search

Example:

```bash
curl -X POST http://localhost:8000/v1/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "k": 3
  }'
```

The endpoint returns relevant document chunks and their metadata.

## Running Tests

Activate the virtual environment:

```bash
source venv/bin/activate
```

Ensure PostgreSQL is running and set the database connection URL:

```bash
export DATABASE_URL="postgresql+psycopg://chatbot_user:your_password@localhost:5432/chatbot_db"
```

Run the test suite:

```bash
pytest -v
```

The tests cover API functionality, including:

- Health checks.
- Request validation.
- PDF document uploads.
- Document metadata retrieval.
- Invalid document handling.
- Chat requests.
- Document search.

## Running the Evaluation

The project includes a retrieval evaluation dataset containing five questions.

Run:

```bash
python -m evaluation.run_evaluation
```

The evaluation checks whether the expected source document appears among the top three retrieved chunks.

The evaluation report is saved to:

```text
evaluation/report.json
```

The report contains:

- Total questions.
- Successful retrievals.
- Retrieval hit rate.
- Retrieved sources.
- Retrieval scores.

**Note:** Retrieval hit rate measures whether the expected source document was retrieved. It does not independently measure the correctness of generated answers.

## Database and Persistence

PostgreSQL stores relational application data, including:

- Document metadata.
- Chat sessions.
- Chat messages.

Database migrations are managed using Alembic.

Docker Compose uses a persistent volume:

```yaml
volumes:
  postgres_data:
```

This allows PostgreSQL data to survive container recreation.

## Troubleshooting

### Docker cannot locate a model file

Ensure the models have been downloaded into the expected directories:

```bash
ls models/llm/
ls models/embedding/
```

### API fails to connect to PostgreSQL

Check that the database container is running:

```bash
docker compose ps
```

Check database logs:

```bash
docker compose logs db
```

Ensure the database hostname is correct:

- Docker: `db`
- Local execution: `localhost`

### API cannot initialize the chatbot

Check the API logs:

```bash
docker compose logs --tail=100 api
```

Verify that the model files and configuration are available inside the container.

### Docker build fails while installing PyTorch

Verify that the required CPU-only PyTorch wheel files exist in:

```text
docker-wheels/
```

### Port already in use

Check which process is using the required port:

```bash
sudo lsof -i :8000
sudo lsof -i :8501
sudo lsof -i :5432
```

## Design Notes

The chatbot follows a Retrieval-Augmented Generation architecture.

The general workflow is:

1. PDF documents are uploaded.
2. Documents are split into smaller chunks.
3. Chunks are converted into embeddings.
4. Embeddings are stored in FAISS.
5. A user submits a question.
6. Relevant chunks are retrieved.
7. Retrieved context is passed to the local Gemma model.
8. The generated answer and associated citations are returned.

The chatbot is designed to answer exclusively from the available PDF documents. When the retrieved context does not contain the answer, it should respond that it does not know rather than inventing information.

The backend returns citation metadata with chat responses. The current Streamlit interface does not display those citations.

---

## Acknowledgements

- LangChain
- HuggingFace
- llama.cpp
- FAISS
- FastAPI
- Streamlit
- PostgreSQL
- Stanford University Machine Learning course materials