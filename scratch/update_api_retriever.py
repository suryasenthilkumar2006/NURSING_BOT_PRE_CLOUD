from pathlib import Path

p = Path("api.py")
content = p.read_text(encoding="utf-8")

old_snippet = """# Lifespan resource manager (Loads retriever once on application startup)
@asynccontextmanager
async def lifespan(app: FastAPI):
    \"\"\"Initialize shared RAG resources once during application startup.\"\"\"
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

    yield"""

new_snippet = """_global_retriever = None

# Lifespan resource manager (Loads retriever once on application startup)
@asynccontextmanager
async def lifespan(app: FastAPI):
    \"\"\"Initialize shared RAG resources once during application startup.\"\"\"
    global _global_retriever
    if not hasattr(app.state, "retriever") or app.state.retriever is None:
        logger.info("Initializing Nursing RAG resources on startup...")
        t0 = time.time()
        preferred_backend = os.getenv("VECTOR_BACKEND", "postgres").strip().lower()
        try:
            app.state.retriever = KnowledgeBaseRetriever(backend=preferred_backend)
            _global_retriever = app.state.retriever
            logger.info(f"KnowledgeBaseRetriever ({preferred_backend}) initialized successfully in {time.time() - t0:.2f}s")
        except Exception as e:
            logger.warning(f"Could not connect to preferred backend '{preferred_backend}': {e}")
            if preferred_backend == "postgres":
                logger.info("PostgreSQL is offline; engaging verified ChromaDB fallback...")
                try:
                    app.state.retriever = KnowledgeBaseRetriever(backend="chroma")
                    _global_retriever = app.state.retriever
                    logger.info("KnowledgeBaseRetriever initialized with ChromaDB fallback.")
                except Exception as ce:
                    logger.critical(f"ChromaDB fallback failed: {ce}")
                    app.state.retriever = None
            else:
                app.state.retriever = None
    else:
        logger.info("KnowledgeBaseRetriever already attached to app.state. Reusing existing instance.")
        _global_retriever = app.state.retriever

    yield"""

old_get_retriever = """# Dependency: Retrieve the initialized KnowledgeBaseRetriever singleton
def get_retriever(request: Request) -> KnowledgeBaseRetriever:
    retriever = getattr(request.app.state, "retriever", None)
    if retriever is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The Knowledge Base Retriever is not initialized or database is unavailable."
        )
    return retriever"""

new_get_retriever = """# Dependency: Retrieve the initialized KnowledgeBaseRetriever singleton
def get_retriever(request: Request) -> KnowledgeBaseRetriever:
    global _global_retriever
    retriever = getattr(request.app.state, "retriever", None) or getattr(app.state, "retriever", None) or _global_retriever
    if retriever is None:
        try:
            preferred_backend = os.getenv("VECTOR_BACKEND", "postgres").strip().lower()
            retriever = KnowledgeBaseRetriever(backend=preferred_backend)
            app.state.retriever = retriever
            _global_retriever = retriever
        except Exception as e:
            logger.error(f"Fallback retriever initialization failed: {e}")
    if retriever is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The Knowledge Base Retriever is not initialized or database is unavailable."
        )
    return retriever"""

content = content.replace(old_snippet, new_snippet)
content = content.replace(old_snippet.replace("\n", "\r\n"), new_snippet.replace("\n", "\r\n"))

content = content.replace(old_get_retriever, new_get_retriever)
content = content.replace(old_get_retriever.replace("\n", "\r\n"), new_get_retriever.replace("\n", "\r\n"))

p.write_text(content, encoding="utf-8")
print("api.py updated.")
