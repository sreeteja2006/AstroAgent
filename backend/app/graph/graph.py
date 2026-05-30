from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from .state import AstroState
from .nodes import chatbot
from .tools import birth_chart_tool, daily_transits_tool, knowledge_lookup_tool
from .router import route_intent


builder = StateGraph(AstroState)
builder.add_node("router", route_intent)

builder.add_node("chatbot", chatbot)

builder.add_node(
    "tools",
    ToolNode([
        birth_chart_tool,
        daily_transits_tool,
        knowledge_lookup_tool,
    ])
)
builder.add_edge(START, "router")

builder.add_edge("router", "chatbot")

builder.add_conditional_edges(
    "chatbot",
    tools_condition
)

builder.add_edge("tools", "chatbot")

memory = MemorySaver()
graph = builder.compile(checkpointer=memory)
