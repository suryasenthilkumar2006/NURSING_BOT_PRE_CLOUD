from pathlib import Path

# 1. Update llm.py
llm_path = Path("llm.py")
llm_content = llm_path.read_text(encoding="utf-8")

# Check if Optional[KnowledgeBaseRetriever] type hint is set
llm_content = llm_content.replace(
    "def generate_answer_detailed(question: str, retriever: KnowledgeBaseRetriever)",
    "def generate_answer_detailed(question: str, retriever: Optional[KnowledgeBaseRetriever] = None)"
)

# In step 4, check if retriever is None
step4_old = """    # Step 4: Retrieve and rerank nursing passages
    print("\\nSearching nursing knowledge base...")
    results = retriever.search(question)"""

step4_new = """    # Step 4: Retrieve and rerank nursing passages
    if retriever is None:
        return {
            "success": False,
            "question": question,
            "answer": "The database retriever is currently unavailable. Please ensure PostgreSQL is running.",
            "sources": [],
            "provider": provider,
            "model": active_model,
            "telemetry": {},
            "error": "Retriever unavailable"
        }

    print("\\nSearching nursing knowledge base...")
    results = retriever.search(question)"""

if "if retriever is None:" not in llm_content:
    llm_content = llm_content.replace(step4_old, step4_new)
    llm_content = llm_content.replace(step4_old.replace("\n", "\r\n"), step4_new.replace("\n", "\r\n"))

llm_path.write_text(llm_content, encoding="utf-8")
print("llm.py updated successfully.")

# 2. Update api.py
api_path = Path("api.py")
api_content = api_path.read_text(encoding="utf-8")

old_get_retriever = """# Dependency: Retrieve the initialized KnowledgeBaseRetriever singleton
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

new_get_retriever = """# Dependency: Retrieve the initialized KnowledgeBaseRetriever singleton
def get_retriever(request: Request) -> Optional[KnowledgeBaseRetriever]:
    global _global_retriever
    retriever = getattr(request.app.state, "retriever", None) or getattr(app.state, "retriever", None) or _global_retriever
    if retriever is None:
        try:
            preferred_backend = os.getenv("VECTOR_BACKEND", "postgres").strip().lower()
            retriever = KnowledgeBaseRetriever(backend=preferred_backend)
            app.state.retriever = retriever
            _global_retriever = retriever
        except Exception as e:
            logger.warning(f"Fallback retriever initialization deferred: {e}")
    return retriever"""

api_content = api_content.replace(old_get_retriever, new_get_retriever)
api_content = api_content.replace(old_get_retriever.replace("\n", "\r\n"), new_get_retriever.replace("\n", "\r\n"))

old_chat_endpoint = """def chat_endpoint(
    req: ChatRequest,
    retriever: KnowledgeBaseRetriever = Depends(get_retriever)
):"""

new_chat_endpoint = """def chat_endpoint(
    req: ChatRequest,
    retriever: Optional[KnowledgeBaseRetriever] = Depends(get_retriever)
):"""

api_content = api_content.replace(old_chat_endpoint, new_chat_endpoint)
api_content = api_content.replace(old_chat_endpoint.replace("\n", "\r\n"), new_chat_endpoint.replace("\n", "\r\n"))

# In chat_endpoint, check if error == "Retriever unavailable"
old_chat_try = """    try:
        detailed_result = llm.generate_answer_detailed(req.question, retriever)"""

new_chat_try = """    try:
        detailed_result = llm.generate_answer_detailed(req.question, retriever)

        if not detailed_result.get("success") and detailed_result.get("error") == "Retriever unavailable":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="The Knowledge Base Retriever is not initialized or database is unavailable."
            )"""

if "detail=\"The Knowledge Base Retriever is not initialized" not in api_content:
    api_content = api_content.replace(old_chat_try, new_chat_try)
    api_content = api_content.replace(old_chat_try.replace("\n", "\r\n"), new_chat_try.replace("\n", "\r\n"))

api_path.write_text(api_content, encoding="utf-8")
print("api.py updated successfully.")

