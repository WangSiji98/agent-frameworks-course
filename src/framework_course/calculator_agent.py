from __future__ import annotations

import sys
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from framework_course.config import make_chat_model
else:
    from .config import make_chat_model


@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers."""
    return a * b


@tool
def days_between(start_date: str, end_date: str) -> int:
    """Return the number of days between two ISO dates."""
    from datetime import date

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)
    return (end - start).days


TOOLS = [add, multiply, days_between]
MODEL = make_chat_model().bind_tools(TOOLS)


def call_model(state: MessagesState):
    response = MODEL.invoke(
        [
            SystemMessage(
                content="You are a careful assistant. Use tools when exact calculation or date math is helpful."
            )
        ]
        + state["messages"]
    )
    return {"messages": [response]}


builder = StateGraph(MessagesState)
builder.add_node("llm", call_model)
builder.add_node("tools", ToolNode(TOOLS))
builder.add_edge(START, "llm")
builder.add_conditional_edges("llm", tools_condition)
builder.add_edge("tools", "llm")

graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content="今天是 2026-04-20。请计算 12 * 13，再告诉我 2026-04-20 到 2026-05-01 相差几天。"
                )
            ]
        }
    )
    for message in result["messages"]:
        message.pretty_print()
