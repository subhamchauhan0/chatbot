from typing import Annotated

from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from ..services.rag_service import get_thread_metadata, get_thread_retriever


search_tool = DuckDuckGoSearchRun()


# InjectedState automatically passes your internal state into a tool function at runtime hiding it from llm
@tool
async def ragTool(query: str, thread_id: Annotated[str, InjectedState("thread_id")]):
    """Retrieve relevant information from the uploaded document for this chat thread."""
    retriever = get_thread_retriever(thread_id)
    if retriever is None:
        return {
            "error": "no document indexed for this chat",
            "query": query,
        }

    result = await retriever.ainvoke(query)
    context = [doc.page_content for doc in result]
    metadata = [doc.metadata for doc in result]
    doc_meta = get_thread_metadata(thread_id) or {}

    return {
        "query": query,
        "context": context,
        "metadata": metadata,
        "filename": doc_meta.get("filename"),
    }
