from pathlib import Path

path = Path("api.py")
content = path.read_text(encoding="utf-8")
content = content.replace("\r\n", "\n")

# 1. Imports
if "import uuid" not in content:
    content = content.replace("import time\n", "import time\nimport uuid\n")
    print("Added import uuid.")

if "from conversation_store import" not in content:
    content = content.replace(
        "import llm\n",
        "import llm\nfrom conversation_store import init_conversation_table, get_recent_history, store_message, clear_session_history\n"
    )
    print("Added conversation_store imports.")

# 2. Add init_conversation_table to lifespan
old_lifespan_init = """        try:
            app.state.retriever = KnowledgeBaseRetriever(backend=preferred_backend)"""

new_lifespan_init = """        # Ensure conversation storage table and index exist
        try:
            init_conversation_table()
        except Exception as e:
            logger.warning(f"Could not initialize conversation storage: {e}")

        try:
            app.state.retriever = KnowledgeBaseRetriever(backend=preferred_backend)"""

if old_lifespan_init in content:
    content = content.replace(old_lifespan_init, new_lifespan_init, 1)
    print("Added init_conversation_table to lifespan.")
else:
    print("WARNING: Could not find old_lifespan_init")

# 3. Update ChatRequest
old_chat_request = """class ChatRequest(BaseModel):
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
        return clean"""

new_chat_request = """class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="The nursing question to answer",
        examples=["What are the career opportunities after B.Sc Nursing?"]
    )
    session_id: Optional[str] = Field(
        default=None,
        max_length=64,
        description="Unique UUID or identifier for the conversation session",
        examples=["d8b67f10-1c4b-4b2a-89a3-5c743e49e29a"]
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

    @field_validator("session_id")
    @classmethod
    def validate_session_id(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        clean = value.strip()
        return clean if clean else None"""

if old_chat_request in content:
    content = content.replace(old_chat_request, new_chat_request, 1)
    print("Updated ChatRequest schema with session_id.")
else:
    print("WARNING: Could not find old_chat_request")

# 4. Update ChatResponse
old_chat_response = """class ChatResponse(BaseModel):
    success: bool = Field(..., description="Whether generation succeeded")
    question: str = Field(..., description="The user's original query")"""

new_chat_response = """class ChatResponse(BaseModel):
    success: bool = Field(..., description="Whether generation succeeded")
    session_id: str = Field(..., description="Active session ID for conversation continuity")
    question: str = Field(..., description="The user's original query")"""

if old_chat_response in content:
    content = content.replace(old_chat_response, new_chat_response, 1)
    print("Updated ChatResponse schema with session_id.")
else:
    print("WARNING: Could not find old_chat_response")

# 5. Update chat_endpoint
old_endpoint = """@app.post(
    "/api/chat",
    response_model=ChatResponse,
    summary="Nursing Question Answering",
    tags=["Chat"]
)
def chat_endpoint(
    req: ChatRequest,
    retriever: Optional[KnowledgeBaseRetriever] = Depends(get_retriever)
):
    \"\"\"
    Submit a nursing question and receive a grounded answer with citations.

    Workflow:
    1. Greeting / Casual query detection (fast bypass).
    2. Dense PostgreSQL retrieval + StructuredQueryEngine numerical seat matrix check.
    3. Cross-Encoder reranking (BAAI/bge-reranker-base).
    4. Grounded answer generation via configured LLM provider (Ollama or OpenAI).
    5. Clean source file citations and telemetry.
    \"\"\"
    try:
        detailed_result = llm.generate_answer_detailed(req.question, retriever)

        if not detailed_result.get("success") and detailed_result.get("error") == "Retriever unavailable":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="The Knowledge Base Retriever is not initialized or database is unavailable."
            )

        return ChatResponse(
            success=detailed_result["success"],
            question=detailed_result["question"],
            answer=detailed_result["answer"],
            sources=detailed_result.get("sources", []),
            provider=detailed_result.get("provider", "unknown"),
            model=detailed_result.get("model", "unknown"),
            telemetry=detailed_result.get("telemetry")
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat request for '{req.question}': {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while generating the answer."
        )"""

new_endpoint = """@app.post(
    "/api/chat",
    response_model=ChatResponse,
    summary="Nursing Question Answering",
    tags=["Chat"]
)
def chat_endpoint(
    req: ChatRequest,
    retriever: Optional[KnowledgeBaseRetriever] = Depends(get_retriever)
):
    \"\"\"
    Submit a nursing question and receive a grounded answer with citations.

    Workflow:
    1. Session ID resolution / generation.
    2. Short-term conversation history retrieval for session context.
    3. Greeting / Casual query detection (fast bypass).
    4. Dense PostgreSQL retrieval + StructuredQueryEngine numerical seat matrix check.
    5. Cross-Encoder reranking (BAAI/bge-reranker-base).
    6. Grounded answer generation with conversational context (Ollama or OpenAI).
    7. Storage of student question and assistant response in conversation database.
    8. Clean source file citations, session ID, and telemetry.
    \"\"\"
    try:
        # Step 1: Resolve or generate session_id
        session_id = req.session_id if req.session_id else str(uuid.uuid4())

        # Step 2: Retrieve bounded short-term conversation history
        history = get_recent_history(session_id)

        # Step 3: Generate answer passing history
        detailed_result = llm.generate_answer_detailed(req.question, retriever, history=history)

        if not detailed_result.get("success") and detailed_result.get("error") == "Retriever unavailable":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="The Knowledge Base Retriever is not initialized or database is unavailable."
            )

        # Step 4: Persist conversation turn in PostgreSQL if generation succeeded
        if detailed_result.get("success") and detailed_result.get("answer"):
            store_message(session_id, "user", req.question)
            store_message(session_id, "assistant", detailed_result["answer"])

        return ChatResponse(
            success=detailed_result["success"],
            session_id=session_id,
            question=detailed_result["question"],
            answer=detailed_result["answer"],
            sources=detailed_result.get("sources", []),
            provider=detailed_result.get("provider", "unknown"),
            model=detailed_result.get("model", "unknown"),
            telemetry=detailed_result.get("telemetry")
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat request for '{req.question}': {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while generating the answer."
        )


@app.get(
    "/api/chat/history/{session_id}",
    summary="Get Session Conversation History",
    tags=["Chat"]
)
def get_session_history_endpoint(session_id: str):
    \"\"\"Retrieve recent message history for a specific session.\"\"\"
    history = get_recent_history(session_id, limit=20)
    return {"session_id": session_id, "messages": history}


@app.delete(
    "/api/chat/history/{session_id}",
    summary="Clear Session Conversation History",
    tags=["Chat"]
)
def clear_session_history_endpoint(session_id: str):
    \"\"\"Clear message history for a specific session.\"\"\"
    success = clear_session_history(session_id)
    return {"session_id": session_id, "cleared": success}"""

if old_endpoint in content:
    content = content.replace(old_endpoint, new_endpoint, 1)
    print("Updated chat_endpoint with session and history handling.")
else:
    print("WARNING: Could not find old_endpoint")

path.write_text(content, encoding="utf-8")
print("api.py successfully updated and saved.")

