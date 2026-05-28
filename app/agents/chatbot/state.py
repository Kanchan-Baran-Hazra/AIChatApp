from typing import TypedDict,Annotated,List
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class ChatState(TypedDict):
    messages:Annotated[List[BaseMessage],add_messages]
    user_name:str
    current_topic:str

