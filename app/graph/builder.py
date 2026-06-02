from langgraph.graph import StateGraph
from .nodes import NodeOperation
from ..models.llm import LLMs
from ..agents.chatbot.state import ChatState
from .edges import connect_graph
from ..memory.checkpointer_ import getCheckpointer
from langgraph.prebuilt import ToolNode,tools_condition


ai_client=LLMs()


ops=NodeOperation(ai_client=ai_client)

graph=StateGraph(ChatState)

graph.add_node("chat_node",ops.agent_node)
graph.add_node('tools',ops.tool_node_fn)

graph=connect_graph(graph)


# 2. Leave this uncompiled at the top level
workflow = None 

# 3. Create a clean async initializer function
async def init_workflow():
    global workflow
    if workflow is None:
        # Fetch the checkpointer inside the active event loop
        memory = await getCheckpointer.get_postgress_memory()
        # Compile it dynamically
        workflow = graph.compile(checkpointer=memory)
    return workflow