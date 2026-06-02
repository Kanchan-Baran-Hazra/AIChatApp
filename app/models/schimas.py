from pydantic import BaseModel
from typing import Literal

class RouteDecision(BaseModel):
    route: Literal[
        "general",
        "rag",
        "tool",
        "rag_and_tool"
    ]
    reason: str