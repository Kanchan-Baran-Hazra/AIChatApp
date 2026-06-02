from langgraph.graph import START,END,StateGraph
from langgraph.prebuilt import tools_condition

def connect_graph(graph:StateGraph) ->StateGraph:
    graph.add_edge(START,"chat_node")
    graph.add_conditional_edges("chat_node", tools_condition)
    graph.add_edge("tools", "chat_node")

    return graph