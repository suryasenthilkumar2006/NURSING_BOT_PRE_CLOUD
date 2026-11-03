"""
FastAPI Backend for Tamil Nadu & India Nursing RAG Chatbot.

Exposes REST APIs for:
- POST /api/chat             (RAG question answering)
- GET  /api/health           (API readiness and uptime)
- GET  /api/database/health  (Live PostgreSQL + pgvector verification)
- GET  /api/info             (Safe application & model metadata)

Architecture:
- Single-instance KnowledgeBaseRetriever managed via FastAPI lifespan (no reloading per request).
- Reuses existing retriever.py, structured_query_engine.py, reranker.py, and llm.py.
- Configurable CORS for React / Vite / CRA frontends.
- Zero secret leakage in endpoints or error payloads.
"""
                                                     
import os
import sys
import time
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Dict, Any
from contextlib import asynccontextmanager

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR))

from dotenv import load_dotenv
load_dotenv(dotenv_path=PROJECT_DIR / ".env")
load_dotenv()

from fastapi import FastAPI, HTTPException, Request, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, field_validator

from retriever import KnowledgeBaseRetriever
from db_connection import get_connection
import llm

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("NursingAPI")

# CORS Origin Configuration
DEFAULT_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8000",
    "http://127.0.0.1:8000"
]
env_origins = os.getenv("ALLOWED_ORIGINS")
if env_origins:
    origins = [o.strip() for o in env_origins.split(",") if o.strip()]
else:
    origins = DEFAULT_ORIGINS


# Lifespan resource manager (Loads retriever once on application startup)
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize shared RAG resources once during application startup."""
    if not hasattr(app.state, "retriever") or app.state.retriever is None:
        logger.info("Initializing Nursing RAG resources on startup...")
        t0 = time.time()
        preferred_backend = os.getenv("VECTOR_BACKEND", "postgres").strip().lower()
        try:
            app.state.retriever = KnowledgeBaseRetriever(backend=preferred_backend)
            logger.info(f"KnowledgeBaseRetriever ({preferred_backend}) initialized successfully in {time.time() - t0:.2f}s")
        except Exception as e:
            logger.warning(f"Could not connect to preferred backend '{preferred_backend}': {e}")
            if preferred_backend == "postgres":
                logger.info("PostgreSQL is offline; engaging verified ChromaDB fallback...")
                try:
                    app.state.retriever = KnowledgeBaseRetriever(backend="chroma")
                    logger.info("KnowledgeBaseRetriever initialized with ChromaDB fallback.")
                except Exception as ce:
                    logger.critical(f"ChromaDB fallback failed: {ce}")
                    app.state.retriever = None
            else:
                app.state.retriever = None
    else:
        logger.info("KnowledgeBaseRetriever already attached to app.state. Reusing existing instance.")

    yield

    logger.info("Shutting down Nursing RAG FastAPI application...")


app = FastAPI(
    title="Nursing Career & Education RAG Chatbot API",
    description=(
        "Official REST API for the Tamil Nadu & India Nursing RAG System. "
        "Provides grounded career pathways, college admissions, and licensing query capabilities."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Attach CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


# Dependency: Retrieve the initialized KnowledgeBaseRetriever singleton
def get_retriever(request: Request) -> KnowledgeBaseRetriever:
    retriever = getattr(request.app.state, "retriever", None)
    if retriever is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The Knowledge Base Retriever is not initialized or database is unavailable."
        )
    return retriever


# ---------------------------------------------------------------------------
# PYDANTIC SCHEMAS
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="The nursing question to answer",
        examples=["What are the career opportunities after B.Sc Nursing?"]
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        clean = value.strip()
        if not clean:
            raise ValueError("Question cannot be empty or contain only whitespace.")
        if len(clean) > 500:
            raise ValueError("Question exceeds maximum allowed length of 500 characters.")
        return clean


class ChatResponse(BaseModel):
    success: bool = Field(..., description="Whether generation succeeded")
    question: str = Field(..., description="The user's original query")
    answer: str = Field(..., description="Evidence-grounded nursing answer")
    sources: List[str] = Field(default_factory=list, description="Verified source files cited")
    provider: str = Field(..., description="Active LLM provider used (ollama or openai)")
    model: str = Field(..., description="Exact LLM model ID used")


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str
    app: str


class DatabaseHealthResponse(BaseModel):
    status: str
    backend: str
    table: str
    total_chunks: int
    pgvector_version: str
    latency_ms: float


class KnowledgeBaseInfo(BaseModel):
    backend: str
    table: str
    total_chunks: int
    embedding_model: str
    embedding_dimensions: int
    reranker_model: str


class LLMInfo(BaseModel):
    active_provider: str
    active_model: str
    fallback_enabled: bool


class AppInfoResponse(BaseModel):
    app_name: str
    version: str
    description: str
    knowledge_base: KnowledgeBaseInfo
    llm: LLMInfo


# ---------------------------------------------------------------------------
# CUSTOM EXCEPTION HANDLERS
# ---------------------------------------------------------------------------

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Format validation errors cleanly without internal trace exposure."""
    errors = exc.errors()
    msg = errors[0].get("msg", "Invalid request body.") if errors else "Invalid request body."
    # Clean up pydantic default prefix if present
    if msg.startswith("Value error, "):
        msg = msg[len("Value error, "):]
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"success": False, "detail": msg}
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Protect internal errors and credentials from leaking to clients."""
    logger.error(f"Unhandled server error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"success": False, "detail": "An internal server error occurred while processing the request."}
    )


# ---------------------------------------------------------------------------
# ENDPOINTS
# ---------------------------------------------------------------------------

@app.get(
    "/api/health",
    response_model=HealthResponse,
    summary="API Health Check",
    tags=["System"]
)
def get_health():
    """Verify that the FastAPI server is running and healthy."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(timezone.utc).isoformat(),
        version="1.0.0",
        app="Nursing RAG Chatbot API"
    )


@app.get(
    "/api/database/health",
    response_model=DatabaseHealthResponse,
    summary="PostgreSQL & pgvector Health Check",
    tags=["System"]
)
def get_database_health():
    """
    Verify live PostgreSQL database connectivity, record counts,
    and pgvector extension status.
    """
    t0 = time.time()
    try:
        conn = get_connection(connect_timeout=3)
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM nursing_documents;")
            chunk_count = cur.fetchone()[0]

            cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector';")
            ext_row = cur.fetchone()
            pgvector_version = ext_row[0] if ext_row else "unknown"

        conn.close()
        latency_ms = round((time.time() - t0) * 1000, 2)

        return DatabaseHealthResponse(
            status="healthy",
            backend="postgres",
            table="nursing_documents",
            total_chunks=chunk_count,
            pgvector_version=pgvector_version,
            latency_ms=latency_ms
        )
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection error: Could not reach PostgreSQL on port 5433."
        )


@app.get(
    "/api/info",
    response_model=AppInfoResponse,
    summary="System and Knowledge Base Information",
    tags=["System"]
)
def get_system_info():
    """Return safe application, knowledge base, and LLM provider configuration."""
    active_provider = os.getenv("LLM_PROVIDER", llm.LLM_PROVIDER).strip().lower()
    active_model = os.getenv("OPENAI_MODEL", llm.OPENAI_MODEL) if active_provider == "openai" else os.getenv("OLLAMA_MODEL", llm.OLLAMA_MODEL)
    fallback_enabled = os.getenv("LLM_FALLBACK_ENABLED", str(llm.LLM_FALLBACK_ENABLED)).strip().lower() in ("true", "1", "yes")

    return AppInfoResponse(
        app_name="Tamil Nadu & India Nursing RAG Chatbot API",
        version="1.0.0",
        description="Evidence-grounded nursing education, career guidance, and licensing assistant",
        knowledge_base=KnowledgeBaseInfo(
            backend=os.getenv("VECTOR_BACKEND", "postgres"),
            table=os.getenv("POSTGRES_TABLE", "nursing_documents"),
            total_chunks=2937,
            embedding_model="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
            embedding_dimensions=384,
            reranker_model="BAAI/bge-reranker-base"
        ),
        llm=LLMInfo(
            active_provider=active_provider,
            active_model=active_model,
            fallback_enabled=fallback_enabled
        )
    )


@app.post(
    "/api/chat",
    response_model=ChatResponse,
    summary="Nursing Question Answering",
    tags=["Chat"]
)
def chat_endpoint(
    req: ChatRequest,
    retriever: KnowledgeBaseRetriever = Depends(get_retriever)
):
    """
    Submit a nursing question and receive a grounded answer with citations.

    Workflow:
    1. Greeting / Casual query detection (fast bypass).
    2. Dense PostgreSQL retrieval + StructuredQueryEngine numerical seat matrix check.
    3. Cross-Encoder reranking (BAAI/bge-reranker-base).
    4. Grounded answer generation via configured LLM provider (Ollama or OpenAI).
    5. Clean source file citations and telemetry.
    """
    try:
        detailed_result = llm.generate_answer_detailed(req.question, retriever)

        return ChatResponse(
            success=detailed_result["success"],
            question=detailed_result["question"],
            answer=detailed_result["answer"],
            sources=detailed_result.get("sources", []),
            provider=detailed_result.get("provider", "unknown"),
            model=detailed_result.get("model", "unknown")
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat request for '{req.question}': {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while generating the answer."
        )


if __name__ == "__main__":
    import uvicorn
    print("\nStarting Nursing RAG FastAPI Server on http://127.0.0.1:8000 ...")
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=False)
