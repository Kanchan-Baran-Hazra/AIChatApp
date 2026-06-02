from app.graph.builder import init_workflow
from langchain_core.messages import HumanMessage
import uuid
import logging
import asyncio

# Silence third-party network request logs from cluttering your terminal stream
logging.getLogger("httpx").setLevel(logging.WARNING)

async def run_my_chatbot(workflow,msg,config):
    
    # 2. Define the starting state (matching your ChatState schema)
    # Replace "messages" or "input" with whatever keys you defined in ChatState
    initial_state = {
        "messages": [HumanMessage(content=msg)]
    }
    
    # 3. Invoke the workflow
    # print("Starting workflow...")
    async for chunk,metadata in workflow.astream(initial_state,config=config,stream_mode='messages'):
        if chunk.content:
            yield chunk.content
    
    # 4. Print the output
    # print("\nWorkflow Final State:")
    # print(response)
    # yield response
# astream
async def main(): 
    
    # 1. Initialize and compile your graph inside the running loop!
    print("Connecting to database and initializing workflow...")
    workflow=await init_workflow()
    config={'configurable':{'thread_id':uuid.uuid4()}}
    while True:
        u_input=input("Enter message:")
        print(f'User:{u_input}')
        if u_input=='exit':
            break
        print('AI: ', end="", flush=True)
        async for token in run_my_chatbot(workflow=workflow, msg=u_input, config=config):
            print(token, end="", flush=True)
        print()

if __name__ == "__main__":
    import sys
    import asyncio
    import selectors

    # FIX: If running on Windows, force asyncio to use the SelectorEventLoop
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
        # Alternatively, for Python 3.12/3.13+, you can use the loop_factory argument:
        # asyncio.run(main(), loop_factory=lambda: asyncio.SelectorEventLoop(selectors.SelectSelector()))
        # But the WindowsSelectorEventLoopPolicy line above is standard and works perfectly!

    # Execute your main function cleanly
    asyncio.run(main())