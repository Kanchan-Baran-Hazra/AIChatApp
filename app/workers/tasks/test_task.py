import time
from app.workers.celery_worker import celery_app

# Define a simulated long-running task
@celery_app.task(name="workers.tasks.process_video")
def process_video(video_id: int):
    print(f"Starting video processing for ID: {video_id}...")
    time.sleep(10)  # Simulating a heavy 10-second processing job
    print(f"Finished processing video {video_id}!")
    return f"Video {video_id} successfully rendered and uploaded!"