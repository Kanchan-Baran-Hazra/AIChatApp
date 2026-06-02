from fastapi import APIRouter
from app.workers.tasks.test_task import process_video
from celery.result import AsyncResult
from app.workers.celery_worker import celery_app


api_test=APIRouter()

@api_test.get('/')
async def api_test_fn() ->str:
    return "Server is running..."












# celecy test
@api_test.post("/trigger-video-job/{video_id}")
def start_processing(video_id: int):
    # .delay() fires the task to CloudAMQP and returns immediately
    task = process_video.delay(video_id)
    
    return {
        "status": "Submitted to Queue",
        "task_id": task.id,
        "note": "Check status using the /status/ endpoint"
    }

@api_test.get("/status/{task_id}")
def check_status(task_id: str):
    # AsyncResult checks RabbitMQ (via the rpc:// backend) for the task state
    task_result = AsyncResult(task_id, app=celery_app)
    
    response = {
        "task_id": task_id,
        "status": task_result.status,  # PENDING, STARTED, SUCCESS, FAILURE
    }
    
    if task_result.ready():
        response["result"] = task_result.result
        
    return response