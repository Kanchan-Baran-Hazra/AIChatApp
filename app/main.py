from app.graph.builder import workflow
from langchain_core.messages import HumanMessage
import uuid

def run_my_chatbot(workflow,msg,config):
    
    # 2. Define the starting state (matching your ChatState schema)
    # Replace "messages" or "input" with whatever keys you defined in ChatState
    initial_state = {
        "messages": [HumanMessage(content=msg)]
    }
    
    # 3. Invoke the workflow
    # print("Starting workflow...")
    for chunk,metadata in workflow.stream(initial_state,config=config,stream_mode='messages'):
        if chunk.content:
            yield chunk.content
    
    # 4. Print the output
    # print("\nWorkflow Final State:")
    # print(response)
    # yield response

if __name__ == "__main__":
    config={'configurable':{'thread_id':uuid.uuid4}}
    while True:
        u_input=input("Enter message:")
        print(f'User:{u_input}')
        if u_input=='exit':
            break
        print('AI: ', end="", flush=True)
        for token in run_my_chatbot(workflow=workflow, msg=u_input, config=config):
            print(token, end="", flush=True)
        print()