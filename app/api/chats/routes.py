import asyncio
from fastapi import APIRouter, Depends, HTTPException,Request
from sse_starlette import EventSourceResponse
from .schimas import SSEDataFormat

from ...graph.builder import init_workflow
from ...main import run_my_chatbot

chat_route=APIRouter()


@chat_route.get("/stream")
async def chat_stream(request: Request, data:SSEDataFormat=Depends()):
    """
    An SSE endpoint that streams the LangGraph chatbot response token-by-token.
    Example URL: /api/chat/stream?message=hello&thread_id=user-session-123
    """
    config = {'configurable': {'thread_id': data.thread_id}}

    async def event_generator():
        try:
            # Run your existing generator function
            # Since run_my_chatbot is synchronous, we run it in an executor 
            # or loop over it smoothly without blocking the async event loop.
            workflow = await init_workflow()  # Ensure workflow is initialized
            async for token in run_my_chatbot(workflow=workflow, msg=data.message, config=config):
                
                # Check if the user disconnected mid-stream (closed their browser)
                if await request.is_disconnected():
                    print("Client disconnected.")
                    break

                # SSE format requires a dict with 'data' or 'event' keys
                yield {
                    "event": "message",
                    "data": token
                }
                
                # Yield control for a microsecond to keep async operations fluid
                await asyncio.sleep(0.01)
                
            # Optional: Send a final event indicating the stream is done
            yield {"event": "done", "data": "[DONE]"}

        except Exception as e:
            yield {"event": "error", "data": str(e)}

    return EventSourceResponse(event_generator())