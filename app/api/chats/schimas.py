from pydantic import BaseModel


class SSEDataFormat(BaseModel):
    message:str
    thread_id:str