from langgraph.graph import StateGraph,START, END
from typing import TypedDict, Literal, Annotated, Dict, Any
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import AIMessage, AIMessageChunk, SystemMessage, HumanMessage, BaseMessage, trim_messages
from langchain_core.prompts import PromptTemplate
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
import json
from .model.model import chat as ChatRequest
import sqlite3
from langchain_groq import ChatGroq
from langsmith import traceable
from langchain_groq import ChatGroq
from langgraph.prebuilt import InjectedState, ToolNode, tools_condition
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from fastapi import UploadFile
from langchain_community.document_loaders import PyPDFLoader,  TextLoader, UnstructuredMarkdownLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
import requests


load_dotenv()

# class ChatState(TypedDict):
#     messages: Annotated[list[BaseMessage], add_messages]

# llm = HuggingFaceEndpoint(
#     repo_id="google/gemma-4-31B-it",
#     task="text-generation"
# )
# chat = ChatHuggingFace(llm=llm)

# def chatnode (state: ChatState):

#     message = state['messages']

#     response = chat.invoke(message)

#     return {'messages': [response]}

# #persistance memory
# checkpointer = MemorySaver()
# graph = StateGraph(ChatState)

# graph.add_node('chat_node',chatnode)
# graph.add_edge(START, 'chat_node')
# graph.add_edge('chat_node', END)

# chatbot = graph.compile(checkpointer=checkpointer)


# # initial_state ={
# #     'messages' : [HumanMessage(content='what is the capital of india')]
# # }

# # res = chatbot.invoke(initial_state)['messages']

# # print (res[-1].content)

# #issue is even having message and passing it it will not have context of the previous chat
# #beacuse the when invoke call a new workflow execute and previous one end
# def getRes(promt: ChatRequest):
#     que = promt.prompt
#     que = que.strip().lower()

#     if que in ['exit', 'bye']:
#        return {"res": 'thank for conversation'}

#     # chatbot.invoke({'':}) llm generate the whole response and then give that 
#     # that response as a whole when we use chatbot.invoke()
#     # response = chatbot.invoke({'messages': [HumanMessage(content=que)]}, config= config)
    

#     # throug using stream we can achive effect of continuos msg sharing 
#     # it means we don't wait for the llm to create full response rather as the output is generated we will send it to the
#     # client
#     config = {'configurable': {"thread_id": str(promt.thread_id)}}
#     response = chatbot.stream(
#         {'messages': [HumanMessage(content=que)]},
#         config=config,
#         stream_mode='messages',
#     )
#     for msg, metadata in response:
#         if msg.content:
#             print(msg.content)
#             yield json.dumps({'content': msg.content}) + '\n'


# # Enter what you want to ask
# # me: what is 2 + 3
# # AI :  2 + 3 = 5
# # me: add 6 to previous result
# # AI :  Since there is no previous result in this conversation, please provide a number to start with, and I will gladly add6 to it for you!
# # me: exit
# # thankyou for conversation

# # we have concept of presestence
# # chatbot.get_state(config=config)


# # we will use pagenation later
# def getChatBackend(id : str, page: int):
#    config = {'configurable': {"thread_id": id}}
#    snapshot = chatbot.get_state(config)
#    chat_history  = snapshot.values.get("messages", [])

#    for msg in chat_history:
#        print(msg)

#    return {"thread_id" : id,
#             "chat": chat_history} 


import asyncio
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import aiosqlite
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver


zapier_mcp_url = os.getenv("connection_URL")
zapier_bearer = os.getenv("Authorizatoin_header")
client = (
    MultiServerMCPClient({
        "zapier_automation": {
            "transport": "streamable_http",
            "url": zapier_mcp_url,
            "headers": {
                "Authorization": zapier_bearer
            }
        }
    })
    if zapier_mcp_url
    else None
)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    thread_id: str

# llm = HuggingFaceEndpoint(
#     repo_id="google/gemma-4-31B-it",
#     task="text-generation"
# )

search_tool = DuckDuckGoSearchRun()

chat_without_tools = ChatGroq(model="openai/gpt-oss-20b")
database_path = Path(__file__).resolve().parents[1] / "chatBoat.db"
db_connection = None
checkpointer = None
chatbot = None
chatbot_lock = asyncio.Lock()
tool_list = ["inspect_zapier_actions", "discover_zapier_actions", "enable_zapier_action", "execute_zapier_write_action"]
async def build_graph():
    tools = [search_tool, ragTool]
    if client is not None:
        extra_tools = await client.get_tools()
        tools.extend((t for t in extra_tools if t.name in tool_list))
    chat = chat_without_tools.bind_tools(tools)
    print(tools)

    
    def chatnode(state: ChatState):
        doc_meta = thread_metadata.get(state.get("thread_id", ""))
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

        message = [system_message, *state["messages"]]
        trimed_msg = trim_messages(messages=message)

        response = chat.invoke(trimed_msg)
        return {"messages": [response]}

    graph = StateGraph(ChatState)
    graph.add_node("chat_node", chatnode)
    graph.add_node("tools", ToolNode(tools))
    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", tools_condition)
    graph.add_edge("tools", "chat_node")
    return graph.compile(checkpointer=checkpointer)

async def get_chatbot():
    global db_connection, checkpointer, chatbot
    if chatbot is None:
        async with chatbot_lock:
            if chatbot is None:
                db_connection = await aiosqlite.connect(database_path)
                checkpointer = AsyncSqliteSaver(db_connection)
                await checkpointer.setup()
                chatbot = await build_graph()
    return chatbot

async def close_chatbot():
    global db_connection, checkpointer, chatbot
    if db_connection is not None:
        await db_connection.close()
        db_connection = None
    checkpointer = None
    chatbot = None


# initial_state ={
#     'messages' : [HumanMessage(content='what is the capital of india')]
# }

# res = chatbot.invoke(initial_state)['messages']

# print (res[-1].content)

#issue is even having message and passing it it will not have context of the previous chat
#beacuse the when invoke call a new workflow execute and previous one end
async def getRes(promt: ChatRequest):

    que = promt.prompt.strip()

    if que in ['exit', 'bye']:
       return

    # chatbot.invoke({'':}) llm generate the whole response and then give that 
    # that response as a whole when we use chatbot.invoke()
    # response = chatbot.invoke({'messages': [HumanMessage(content=que)]}, config= config)
    

    # throug using stream we can achive effect of continuos msg sharing 
    # it means we don't wait for the llm to create full response rather as the output is generated we will send it to the
    # client
    config = {'configurable': {"thread_id": str(promt.thread_id)},
              'metadata': {
                  "thread_id": str(promt.thread_id)
              }, 
              "run_name" : "chat_turn"
              }
    try:
        graph = await get_chatbot()

        response = graph.astream(
            {
                'messages': [HumanMessage(content=que)],
                'thread_id': str(promt.thread_id),
            },
            config=config,
            stream_mode='messages',
        )

        async for msg, metadata in response:
            if (
                isinstance(msg, AIMessageChunk)
                and metadata.get("langgraph_node") == "chat_node"
                and msg.content
            ):
                yield json.dumps({'content': msg.content}) + '\n'
    except Exception as exc:
        yield json.dumps({'error': str(exc)}) + '\n'


# Enter what you want to ask
# me: what is 2 + 3
# AI :  2 + 3 = 5
# me: add 6 to previous result
# AI :  Since there is no previous result in this conversation, please provide a number to start with, and I will gladly add6 to it for you!
# me: exit
# thankyou for conversation

# we have concept of presestence
# chatbot.get_state(config=config)


# we will use pagenation later
async def getChatBackend(id : str, page: int):
    graph = await get_chatbot()
    config = {'configurable': {"thread_id": id}}
    snapshot = await graph.aget_state(config)
    chat_history  = snapshot.values.get("messages", [])

    for msg in chat_history:
        print(msg)

    return {"thread_id" : id,
                "chat": chat_history} 

    
# check pointer.list function
async def reterive_allThread():

    await get_chatbot()
    all_thread = set()
    async for items in checkpointer.alist(None):
        all_thread.add(items.config['configurable']['thread_id'])

    return list(all_thread)


# rag function

embedding = None

def get_embedding():
    global embedding
    if embedding is None:
        embedding = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
        )
    return embedding

thread_reriever: Dict[str, Any] = {}
thread_metadata: Dict[str, dict] = {}


def readFile(suffix_name: str, uploaded_file_name: str):
    match suffix_name:
        case ".pdf":
            return PyPDFLoader(uploaded_file_name).load()
        case ".doc":
            return Docx2txtLoader(uploaded_file_name).load()
        case ".txt":
            return TextLoader(uploaded_file_name, encoding='utf-8').load()
        case ".md":
            return UnstructuredMarkdownLoader(uploaded_file_name, mode="single").load()
        case _:
            return None
        

async def ragFunc(file: UploadFile, thread_id: str, content):

    filename = file.filename or "upload.pdf"
    suffix = Path(filename).suffix or ".pdf"
    with NamedTemporaryFile(suffix=suffix) as uploaded_file:
        # write content to the uploaded file
        uploaded_file.write(content)
        # make sure file is stored in memory before reading 
        uploaded_file.flush()
        
        docs = readFile(suffix, uploaded_file.name)
        if docs == None:
            return {
                "error": "wrong file type"
            }

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_documents(docs)

    vector_store = FAISS.from_documents(chunks, embedding=get_embedding())
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4},
    )

    thread_reriever[thread_id] = retriever
    thread_metadata[thread_id] = {
        "filename": filename,
        "filesize": len(content),
        "chunksize": len(chunks),
    }

    return {
        "thread_id": thread_id,
        'thread_metadata': thread_metadata[thread_id],
    }

# InjectedState automatically passes your internal state into a tool function at runtime hiding it from llm
@tool 
async def ragTool(query: str, thread_id: Annotated[str, InjectedState("thread_id")]):
    """Retrieve relevant information from the uploaded PDF for this chat thread.
    """

    retriever = thread_reriever.get(thread_id)

    if retriever is None:
        return {
            "error":"no document indexed for this chat",
            "query": query,
        }

    result = await retriever.invoke(query)
    context = [doc.page_content for doc in result]
    metadata = [doc.metadata for doc in result]

    return {
        "query": query,
        "context": context,
        "metadata": metadata,
        "filename": thread_metadata[thread_id].get('filename')
    }