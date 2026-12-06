from pathlib import Path

# 1. Update llm.py
llm_path = Path("llm.py")
llm_text = llm_path.read_text(encoding="utf-8").replace("\r\n", "\n")

old_llm_sig = "def generate_answer_detailed(question: str, retriever: Optional[KnowledgeBaseRetriever] = None, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:"
new_llm_sig = "def generate_answer_detailed(question: str, retriever: Optional[KnowledgeBaseRetriever] = None, history: Optional[List[Dict[str, str]]] = None, search_query: Optional[str] = None) -> Dict[str, Any]:"

if old_llm_sig in llm_text:
    llm_text = llm_text.replace(old_llm_sig, new_llm_sig, 1)
    print("Updated generate_answer_detailed signature.")
else:
    print("WARNING: Could not find generate_answer_detailed signature!")

old_search_call = """    print("\\nSearching nursing knowledge base...")
    results = retriever.search(question)"""

new_search_call = """    retrieval_query = search_query.strip() if search_query and search_query.strip() else question
    print(f"\\nSearching nursing knowledge base with query: '{retrieval_query}'...")
    results = retriever.search(retrieval_query)"""

if old_search_call in llm_text:
    llm_text = llm_text.replace(old_search_call, new_search_call, 1)
    print("Updated retriever.search invocation with retrieval_query.")
else:
    print("WARNING: Could not find old_search_call!")

old_gen_ans_sig = "def generate_answer(question: str, retriever: KnowledgeBaseRetriever, history: Optional[List[Dict[str, str]]] = None) -> str:"
new_gen_ans_sig = "def generate_answer(question: str, retriever: KnowledgeBaseRetriever, history: Optional[List[Dict[str, str]]] = None, search_query: Optional[str] = None) -> str:"

if old_gen_ans_sig in llm_text:
    llm_text = llm_text.replace(old_gen_ans_sig, new_gen_ans_sig, 1)
    print("Updated generate_answer signature.")

old_gen_ans_call = "res = generate_answer_detailed(question, retriever, history=history)"
new_gen_ans_call = "res = generate_answer_detailed(question, retriever, history=history, search_query=search_query)"

if old_gen_ans_call in llm_text:
    llm_text = llm_text.replace(old_gen_ans_call, new_gen_ans_call, 1)
    print("Updated generate_answer body.")

llm_path.write_text(llm_text, encoding="utf-8")
print("llm.py saved.")


# 2. Update api.py
api_path = Path("api.py")
api_text = api_path.read_text(encoding="utf-8").replace("\r\n", "\n")

if "from query_rewriter import rewrite_query" not in api_text:
    api_text = api_text.replace(
        "from conversation_store import init_conversation_table, get_recent_history, store_message, clear_session_history\n",
        "from conversation_store import init_conversation_table, get_recent_history, store_message, clear_session_history\nfrom query_rewriter import rewrite_query\n"
    )
    print("Added query_rewriter import to api.py.")

old_api_endpoint = """        # Step 2: Retrieve bounded short-term conversation history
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
        )"""

new_api_endpoint = """        # Step 2: Retrieve bounded short-term conversation history
        history = get_recent_history(session_id)

        # Step 3: Contextual query rewriting (generates standalone search query if dependent)
        search_query, was_rewritten, rewriter_telem = rewrite_query(req.question, history)

        # Step 4: Generate answer passing original question, history, and search_query
        detailed_result = llm.generate_answer_detailed(
            req.question,
            retriever,
            history=history,
            search_query=search_query
        )

        if not detailed_result.get("success") and detailed_result.get("error") == "Retriever unavailable":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="The Knowledge Base Retriever is not initialized or database is unavailable."
            )

        # Step 5: Persist conversation turn in PostgreSQL (ONLY original student question and assistant response)
        if detailed_result.get("success") and detailed_result.get("answer"):
            store_message(session_id, "user", req.question)
            store_message(session_id, "assistant", detailed_result["answer"])

        # Attach query rewriting telemetry
        telemetry = detailed_result.get("telemetry") or {}
        telemetry["was_rewritten"] = was_rewritten
        if was_rewritten:
            telemetry["rewritten_query"] = search_query
            telemetry["rewrite_latency_ms"] = rewriter_telem.get("latency_ms")

        return ChatResponse(
            success=detailed_result["success"],
            session_id=session_id,
            question=detailed_result["question"],
            answer=detailed_result["answer"],
            sources=detailed_result.get("sources", []),
            provider=detailed_result.get("provider", "unknown"),
            model=detailed_result.get("model", "unknown"),
            telemetry=telemetry
        )"""

if old_api_endpoint in api_text:
    api_text = api_text.replace(old_api_endpoint, new_api_endpoint, 1)
    print("Updated api.py chat_endpoint with contextual query rewriting.")
else:
    print("WARNING: Could not find old_api_endpoint in api.py!")

api_path.write_text(api_text, encoding="utf-8")
print("api.py saved.")

