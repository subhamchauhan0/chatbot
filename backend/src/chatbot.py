from langgraph.graph import StateGraph,START, END
from typing import TypedDict, Literal, Annotated
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from langchain_core.prompts import PromptTemplate
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from langgraph.checkpoint.memory import MemorySaver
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
thread_id = '1'
config = {'configurable': {"thread_id": thread_id}}


def getRes(promt: ChatRequest):
    que = promt.prompt
    que = que.strip().lower()

    if que in ['exit', 'bye']:
       return {"res": 'thank for conversation'}

    response = chatbot.invoke({'messages': [HumanMessage(content=que)]}, config= config)

    return {'res': response['messages'][-1].content}


# Enter what you want to ask
# me: what is 2 + 3
# AI :  2 + 3 = 5
# me: add 6 to previous result
# AI :  Since there is no previous result in this conversation, please provide a number to start with, and I will gladly add6 to it for you!
# me: exit
# thankyou for conversation

# we have concept of presestence
# chatbot.get_state(config=config)