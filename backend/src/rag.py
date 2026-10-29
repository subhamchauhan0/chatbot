from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from typing import Annotated, TypedDict
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, BaseMessage
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_groq import ChatGroq


load_dotenv()
embedding = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",

)

llm = ChatGroq(model="openai/gpt-oss-20b")

loader = PyPDFLoader('book.pdf')
doc = loader.load()

splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
chunk = splitter.split_documents(doc)

vector_store = FAISS.from_documents(chunk, embedding=embedding)
reteriver = vector_store.as_retriever(search_type='similarity', search_kwargs={'k':4}) 

def retreive(query: str):   
    result = reteriver.invoke(query)
    return result

@tool
def rag_tool(query):
    """
     
    Retrieve relevant information from the pdf document.
    Use this tool when the user asks factual / conceptual questions
    that might be answered from the stored documents.

    """

    result = retreive(query)

    context = [doc.page_content for doc in result]
    metadata = [doc.metadata for doc in result]

    return {
        'query' : query,
        'context': context,
        'metadata': metadata
    }

tools = [rag_tool]

llm_with_tools = llm.bind_tools(tools);

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):

    messages = state['messages']

    response = llm_with_tools.invoke(messages)

    return {'messages': [response]}

tool_node = ToolNode(tools)

graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, 'chat_node')
graph.add_conditional_edges('chat_node', tools_condition)
graph.add_edge('tools', 'chat_node')
graph.add_edge('chat_node', END)

chatbot = graph.compile()


chatbot.invoke ({
    "messages": [
        HumanMessage(
            content=(
                "using the pdf notes, explain how to find the ideal value of k in knn"
            )
        )
    ]
})





