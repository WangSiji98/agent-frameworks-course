from __future__ import annotations

import sys
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from framework_course.config import make_chat_model
else:
    from .config import make_chat_model


MODEL = make_chat_model(temperature=0)


def call_model(state: MessagesState):
    response = MODEL.invoke(
        [
            SystemMessage(
                content="You are a concise teacher. Remember facts from the same thread and use them when helpful."
            )
        ]
        + state["messages"]
    )
    return {"messages": [response]}


builder = StateGraph(MessagesState)
builder.add_node("llm", call_model)
builder.add_edge(START, "llm")
graph = builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "lesson-1"}}

    first = graph.invoke(
        {"messages": [HumanMessage(content="Hi, my name is Siji and I am studying LangGraph.")]},
        config=config,
    )
    print(first["messages"][-1].content)

    second = graph.invoke(
        {"messages": [HumanMessage(content="What is my name and what am I studying?")]},
        config=config,
    )
    print(second["messages"][-1].content)
