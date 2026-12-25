import asyncio
import json
from typing import Annotated, TypedDict

import aiosqlite
from dotenv import load_dotenv
from langchain_core.messages import (
    AIMessageChunk,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    trim_messages,
)
from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from ..config import settings
from ..schemas.chat import ChatRequest
from ..services.rag_service import delete_thread_index, get_thread_metadata
from .mcp_client import get_filtered_mcp_tools
from .tools import ragTool, search_tool


load_dotenv(settings.data_dir.parent.parent / ".env")


class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    thread_id: str


# llm = HuggingFaceEndpoint(
#     repo_id="google/gemma-4-31B-it",
#     task="text-generation"
# )
_chat_model = ChatGroq(model=settings.groq_model)
_db_connection: aiosqlite.Connection | None = None
_checkpointer: AsyncSqliteSaver | None = None
_chatbot = None
_chatbot_lock = asyncio.Lock()


def _approx_token_count(messages: list[BaseMessage]) -> int:
    return sum(len(str(msg.content)) // 4 + 4 for msg in messages)


async def build_graph():
    tools = [search_tool, ragTool]
    tools.extend(await get_filtered_mcp_tools())
    chat = _chat_model.bind_tools(tools)

    def chatnode(state: ChatState):
        doc_meta = get_thread_metadata(state.get("thread_id", ""))
        if doc_meta:
            doc_instruction = (
                f"A document named '{doc_meta['filename']}' is uploaded and indexed for this chat thread. "
                "When the user asks about the uploaded file or its contents, you MUST call `ragTool` to retrieve information from it."
            )
        else:
            doc_instruction = (
                "No document is currently uploaded for this chat thread. "
                "If the user asks about an uploaded PDF or document, ask them to upload one."
            )

        system_message = SystemMessage(
            content=(
                "You are a helpful assistant. You can use `ragTool` for uploaded documents, "
                "and web search or zapier_mcp tools when helpful. "
                + doc_instruction
            )
        )
        
        trimmed = trim_messages(
            messages=[system_message, *state["messages"]],
            max_tokens=settings.max_history_tokens,
            strategy="last",
            token_counter=_approx_token_count,
            include_system=True,
            start_on="human",
            allow_partial=False,
        )
        response = chat.invoke(trimmed)
        return {"messages": [response]}

    graph = StateGraph(ChatState)
    graph.add_node("chat_node", chatnode)
    graph.add_node("tools", ToolNode(tools))
    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", tools_condition)
    graph.add_edge("tools", "chat_node")
    return graph.compile(checkpointer=_checkpointer)


async def get_chatbot():
    global _db_connection, _checkpointer, _chatbot
    if _chatbot is None:
        async with _chatbot_lock:
            if _chatbot is None:
                _db_connection = await aiosqlite.connect(settings.database_path)
                _checkpointer = AsyncSqliteSaver(_db_connection)
                await _checkpointer.setup()
                _chatbot = await build_graph()
    return _chatbot


async def close_chatbot():
    global _db_connection, _checkpointer, _chatbot
    if _db_connection is not None:
        await _db_connection.close()
        _db_connection = None
    _checkpointer = None
    _chatbot = None


# issue is even having message and passing it it will not have context of the previous chat
# because when invoke is called a new workflow executes and the previous one ends
# through using stream we can achieve effect of continuous msg sharing
# it means we don't wait for the llm to create full response rather as the output is generated we will send it to the client
async def stream_chat_response(prompt_req: ChatRequest):
    query = prompt_req.prompt.strip()
    if query.lower() in {"exit", "bye"}:
        yield json.dumps({"content": "Thank you for the conversation."}) + "\n"
        return
    # langsmith config, set thread id for chat
    config = {
        "configurable": {"thread_id": str(prompt_req.thread_id)},
        "metadata": {"thread_id": str(prompt_req.thread_id)},
        "run_name": "chat_turn",
    }

    try:
        graph = await get_chatbot()
        # stream response
        response = graph.astream(
            {
                "messages": [HumanMessage(content=query)],
                "thread_id": str(prompt_req.thread_id),
            },
            config=config,
            stream_mode="messages",
        )

        async for msg, metadata in response:
            if (
                isinstance(msg, AIMessageChunk)
                and metadata.get("langgraph_node") == "chat_node"
                and msg.content
            ):   
                #yield is like return but it does not exit the function
                yield json.dumps({"content": msg.content}) + "\n"
    except Exception as exc:
        yield json.dumps({"error": str(exc)}) + "\n"


# we have concept of persistence
# chatbot.get_state(config=config)
# we will use pagination later
async def get_chat_history(thread_id: str, page: int = 1) -> list[dict]:
    graph = await get_chatbot()
    config = {"configurable": {"thread_id": thread_id}}
    snapshot = await graph.aget_state(config)
    chat_history = snapshot.values.get("messages", [])

    messages = []
    for msg in chat_history:
        if msg.type not in ("human", "ai") or not msg.content:
            continue
        role = "user" if msg.type == "human" else "assistant"
        messages.append({"role": role, "content": msg.content})
    return messages


def _extract_thread_title(checkpoint: dict) -> str:
    messages = checkpoint.get("channel_values", {}).get("messages", [])
    for msg in messages:
        if getattr(msg, "type", None) == "human" and getattr(msg, "content", None):
            text = " ".join(str(msg.content).split())
            return text[:42] + ("..." if len(text) > 42 else "")
    return "New conversation"


# checkpointer.list function
async def retrieve_all_threads() -> list[dict[str, str]]:
    await get_chatbot()
    if _checkpointer is None:
        return []
    seen: set[str] = set()
    threads: list[dict[str, str]] = []
    async for item in _checkpointer.alist(None):
        thread_id = str(item.config["configurable"]["thread_id"])
        if thread_id in seen:
            continue
        seen.add(thread_id)
        threads.append(
            {
                "thread_id": thread_id,
                "title": _extract_thread_title(item.checkpoint),
            }
        )
    return threads


async def delete_thread(thread_id: str) -> None:
    await get_chatbot()
    if _checkpointer is not None:
        await _checkpointer.adelete_thread(thread_id)
    delete_thread_index(thread_id)
