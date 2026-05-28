from langgraph.graph import START,END,StateGraph

def connect_graph(graph:StateGraph) ->StateGraph:
    graph.add_edge(START,"chat_node")
    graph.add_edge("chat_node",END)

    return graph