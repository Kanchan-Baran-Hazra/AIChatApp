from ..agents.chatbot.state import ChatState


class NodeOperation:
    def __init__(self,ai_client):
        self.ai_client=ai_client

    def chat_node(self,state:ChatState) ->dict:
        # print("--- Running Assistant ---")
        response=self.ai_client.model3.invoke(state["messages"])

        return {'messages':[response]}