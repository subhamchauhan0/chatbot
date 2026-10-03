from langgraph.graph import StateGraph,START, END
from typing import TypedDict, Literal, Annotated
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from langchain_core.prompts import PromptTemplate
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from langgraph.checkpoint.memory import MemorySaver
import json
from .model.model import chat as ChatRequest
load_dotenv()

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

llm = HuggingFaceEndpoint(
    repo_id="google/gemma-4-31B-it",
    task="text-generation"
)
chat = ChatHuggingFace(llm=llm)

def chatnode (state: ChatState):

    message = state['messages']

    response = chat.invoke(message)

    return {'messages': [response]}

#persistance memory
checkpointer = MemorySaver()
graph = StateGraph(ChatState)

graph.add_node('chat_node',chatnode)
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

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
    config = {'configurable': {"thread_id": str(promt.thread_id)}}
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