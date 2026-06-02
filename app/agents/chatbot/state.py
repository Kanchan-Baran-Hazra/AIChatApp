from typing import TypedDict,Annotated,List
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class ChatState(TypedDict):
    messages:Annotated[List[BaseMessage],add_messages]
    user_name:str
    current_topic:str

    route: str | None

    retrieved_docs: list
    tool_results: list

    context: str

    user_id: str
    thread_id: str

    final_answer: str | None

