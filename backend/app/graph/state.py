from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages


class AstroState(TypedDict):
    messages: Annotated[list, add_messages]
    birth_data: dict | None
    intent: str | None
