from celery import Celery
# from ..core.config import Config

celery_app = Celery(
    "worker",
    broker="amqps://wwlwfcmi:ts8ZaTDNI_ErN_sOVwQmrLK60tixTcU6@lionfish.rmq.cloudamqp.com/wwlwfcmi",
    backend="rpc://"
)

celery_app.conf.update(
    task_track_started=True,
    broker_use_ssl=True,  # SSL config is required because CloudAMQP uses secure amqps:// ports (5671)
    # 🌟 This tells Celery where to find your tasks without hard-importing them here!
    imports=("workers.tasks.test_task",)  # Celery
)