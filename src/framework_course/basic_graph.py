from __future__ import annotations

from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph


class LessonState(TypedDict):
    topic: str
    outline: list[str]
    draft: str


def plan_lesson(state: LessonState) -> LessonState:
    topic = state["topic"]
    return {
        "outline": [
            f"What problem does {topic} solve?",
            f"What are the core primitives in {topic}?",
            f"When should you use {topic}?",
        ]
    }


def write_draft(state: LessonState) -> LessonState:
    lines = "\n".join(f"- {item}" for item in state["outline"])
    return {
        "draft": f"Mini lesson for {state['topic']}:\n{lines}",
    }


builder = StateGraph(LessonState)
builder.add_node("plan_lesson", plan_lesson)
builder.add_node("write_draft", write_draft)
builder.add_edge(START, "plan_lesson")
builder.add_edge("plan_lesson", "write_draft")
builder.add_edge("write_draft", END)

graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke({"topic": "LangGraph", "outline": [], "draft": ""})
    print(result["draft"])
