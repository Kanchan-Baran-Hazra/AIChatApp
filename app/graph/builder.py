from langgraph.graph import StateGraph
from .nodes import NodeOperation
from ..models.llm import LLMs
from ..agents.chatbot.state import ChatState
from .edges import connect_graph
from ..memory.checkpointer_ import getCheckpointer


ai_client=LLMs()

ops=NodeOperation(ai_client=ai_client)

graph=StateGraph(ChatState)

graph.add_node("chat_node",ops.chat_node)

graph=connect_graph(graph)


workflow=graph.compile(checkpointer=getCheckpointer.get_postgress_memory())