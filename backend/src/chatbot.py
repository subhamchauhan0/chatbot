from langgraph.graph import StateGraph,START, END
from typing import TypedDict, Literal, Annotated
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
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
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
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



class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# llm = HuggingFaceEndpoint(
#     repo_id="google/gemma-4-31B-it",
#     task="text-generation"
# )

search_tool = DuckDuckGoSearchRun()

@tool
def calculator(a: float, b: float, operator: str) -> dict:
    """Calculate two numbers. Use sum/add/+, sub/subtract/-, mul/multiply/times/*, div/divide//, or mod/% as operator."""
    operator = operator.lower().strip()
    if operator in ("sum", "add", "+"):
        answer = a + b
    elif operator in ("sub", "subtract", "-"):
        answer = a - b
    elif operator in ("mul", "multiply", "times", "*"):
        answer = a * b
    elif operator in ("div", "divide", "/"):
        if b == 0:
            return {"error": "Division by zero is not allowed"}
        answer = a / b
    elif operator in ("mod", "%"):
        answer = a % b
    else:
        return {"error": "Unsupported operator. Use sum, sub, mul, div, or mod."}

    return {"first input": a, "second_input": b, "result": answer}


@tool
def get_stock_price(symbol: str) -> dict:
    """
    Fetch latest stock price for a given symbol (e.g. 'AAPL', 'TSLA') 
    using Alpha Vantage with API key in the URL.
    """
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey=7LEG22KQV996FLU3"
    r = requests.get(url)
    return r.json()


tools = [search_tool, calculator, get_stock_price]


chat  = ChatGroq(model="openai/gpt-oss-20b").bind_tools(tools)



def chatnode (state: ChatState):

    message = state['messages']

    response = chat.invoke(message)

    return {'messages': [response]}

#persistance memory
conn = sqlite3.connect(database='chatBoat.db', check_same_thread=False)
checkpointer = SqliteSaver(conn)
graph = StateGraph(ChatState)

toolNode = ToolNode(tools)
graph.add_node('chat_node',chatnode)
graph.add_node('tools', toolNode)
graph.add_edge(START, 'chat_node')
graph.add_conditional_edges('chat_node', tools_condition)
graph.add_edge('tools', 'chat_node')


chatbot = graph.compile(checkpointer=checkpointer)


# initial_state ={
#     'messages' : [HumanMessage(content='what is the capital of india')]
# }

# res = chatbot.invoke(initial_state)['messages']

# print (res[-1].content)

#issue is even having message and passing it it will not have context of the previous chat
#beacuse the when invoke call a new workflow execute and previous one end
def getRes(promt: ChatRequest):
    que = promt.prompt
    que = que.strip().lower()

    if que in ['exit', 'bye']:
       return {"res": 'thank for conversation'}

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
    
    response = chatbot.stream(
        {'messages': [HumanMessage(content=que)]},
        config=config,
        stream_mode='messages',
    )
    for msg, metadata in response:
        if msg.content:
            print(msg.content)
            yield json.dumps({'content': msg.content}) + '\n'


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
def getChatBackend(id : str, page: int):
   config = {'configurable': {"thread_id": id}}
   snapshot = chatbot.get_state(config)
   chat_history  = snapshot.values.get("messages", [])

   for msg in chat_history:
       print(msg)

   return {"thread_id" : id,
            "chat": chat_history} 

 
# check pointer.list function
def reterive_allThread():
    all_thread = set()
    for items in checkpointer.list(None):
        all_thread.add(items.config['configurable']['thread_id'])

    return list(all_thread)
