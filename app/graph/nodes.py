from groq import APIError

from ..agents.chatbot.state import ChatState
from langgraph.prebuilt import ToolNode


class NodeOperation:
    def __init__(self, ai_client):
        self.ai_client = ai_client
        self.tool_node=None # Always allow tools for demonstration)

    async def chat_node(self, state: ChatState) -> dict:
        # print("--- Running Assistant ---")
        response = await self.ai_client.model1.ainvoke(state["messages"])

        return {"messages": [response]}

    async def agent_node(self, state: ChatState) -> dict:
        messages = state["messages"]

        try:
            # 1. Fetch the model instance with bound MCP tools (Awaited!)
            model = await self.ai_client.async_model1_with_tools()
        
            # 2. Invoke the model asynchronously
            response = await model.ainvoke(messages)
            print("\n================ all state ==================")
            print(f'Response: {response.content}')
            print("================================")

            return {"messages": [response]}      #need to change after testing
        except APIError as e:
            print("\n========== GROQ ERROR ==========")

            print("Exception:", e)
        
            if hasattr(e, "body"):
                print("Body:", e.body)
        
            if hasattr(e, "response"):
                print("Response:", e.response)
        
            print("================================\n")
        
            raise

    
    
    async def tool_node_fn(self, state: ChatState) -> dict:
        if self.tool_node is None:
            self.tool_node = ToolNode(await self.ai_client.get_tools()) 
        return self.tool_node
