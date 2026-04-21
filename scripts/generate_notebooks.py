from __future__ import annotations

from pathlib import Path
from textwrap import dedent

import nbformat as nbf


ROOT = Path(__file__).resolve().parents[1]
KERNEL = {
    "kernelspec": {"display_name": "Python (langgraph)", "language": "python", "name": "langgraph"},
    "language_info": {"name": "python", "version": "3.11"},
}


def md(text: str):
    return nbf.v4.new_markdown_cell(dedent(text).strip() + "\n")


def code(text: str):
    return nbf.v4.new_code_cell(dedent(text).strip() + "\n")


def write_notebook(name: str, cells: list) -> None:
    nb = nbf.v4.new_notebook(cells=cells, metadata=KERNEL)
    nbf.write(nb, ROOT / name)


write_notebook(
    "framework_01_why_frameworks.ipynb",
    [
        md(
            """
            # Framework 第 01 课：为什么 Agent 走到后面几乎都会遇到框架

            前面你已经学过：

            - 手写 agent loop
            - tool use
            - MCP
            - memory / planning / verification

            走到这一步，一个自然问题就会出现：

            > 如果我已经能手写 agent，为什么还需要框架？

            一句话版：

            **框架不是替你思考，而是帮你把重复的编排工作标准化。**
            """
        ),
        md(
            """
            ## 一个非常实际的拐点

            手写 agent 在前几课很好，因为你能看清原理。

            但当系统开始变复杂时，你会反复遇到这些问题：

            - state 怎么传
            - 多步循环怎么写得稳定
            - tool call 和条件分支怎么接
            - memory / persistence 怎么接
            - human-in-the-loop 怎么暂停和恢复

            框架的价值，往往在这里开始变明显。
            """
        ),
        md(
            """
            ## LangChain、LangGraph、Deep Agents 怎么看

            按官方文档的定位，可以粗略理解成：

            - `LangChain`：更高层、更快上手的 agent 抽象和组件集
            - `LangGraph`：更底层、更强调状态和编排的 agent orchestration framework
            - `Deep Agents`：更“电池齐全”的现代 agent 方案

            所以 LangGraph 的位置更像：

            **当你想对 agent 的流程、状态、控制流有更强掌控时，用它。**
            """
        ),
        md(
            """
            ## 为什么我们先学 LangGraph

            因为它和你前面已经学过的内容连接得最自然：

            - 你已经懂 loop
            - 你已经懂 tool use
            - 你已经懂 memory / HITL / verification 的重要性

            LangGraph 的好处是，它把这些东西都放进一个更明确的“图”里。
            """
        ),
        md(
            """
            ## 本课工程直觉

            1. **学框架不是为了跳过原理，而是为了把原理变成更可维护的系统。**
            2. **LangGraph 最适合你现在这个阶段，因为你已经理解了它背后的 agent 原语。**
            3. **先学低层编排框架，再看更高层 agent 产品，会更容易抓住本质。**
            """
        ),
    ],
)

write_notebook(
    "framework_02_langgraph_primitives.ipynb",
    [
        md(
            """
            # Framework 第 02 课：LangGraph 核心原语，State / Node / Edge 到底在说什么

            LangGraph 最核心的心智模型非常简单：

            > 把 agent workflow 看成一个会不断更新 state 的图。
            """
        ),
        md(
            """
            ## 1. State

            `State` 是当前快照。

            它回答的是：

            - 现在系统知道什么
            - 到目前为止产生了什么中间结果
            - 下一步要依据什么做决策
            """
        ),
        code(
            """
            from typing_extensions import TypedDict


            class LessonState(TypedDict):
                topic: str
                outline: list[str]
                draft: str
            """
        ),
        md(
            """
            ## 2. Node

            `Node` 本质上就是函数。

            它接收当前 state，做一些计算或副作用，然后返回 state 的更新。

            所以你可以把 node 理解成：

            - 一个 LLM 调用
            - 一个工具调用
            - 一个普通 Python 函数
            """
        ),
        md(
            """
            ## 3. Edge

            `Edge` 决定下一步去哪。

            有两种最常见的情况：

            - 固定边：做完 A 就去 B
            - 条件边：根据当前结果决定去 B、C 或结束
            """
        ),
        md(
            """
            ## 4. START 和 END

            这是两个特殊节点：

            - `START`：入口
            - `END`：终点

            你可以把它们看成图的边界。
            """
        ),
        md(
            """
            ## 5. 编译 graph

            在 LangGraph 里，定义完 state、nodes、edges 以后，还要 `compile()`。

            这一步的作用很像：

            - 结构检查
            - 把图变成可执行对象
            - 在这里接入 checkpointer、breakpoint 等 runtime 能力
            """
        ),
        md(
            """
            ## 本课工程直觉

            1. **LangGraph 的本质不是“更多 agent 魔法”，而是“把 workflow 明确表示成图”。**
            2. **Node 做事，Edge 决定路由，State 承载上下文。**
            3. **一旦这三个原语想清楚，LangGraph 就不会显得神秘。**
            """
        ),
    ],
)

write_notebook(
    "framework_03_first_state_graph.ipynb",
    [
        md(
            """
            # Framework 第 03 课：写一个最小 LangGraph Workflow

            我们先不碰 LLM。

            这是非常重要的一步，因为它能帮你把注意力放在：

            - state 怎么流动
            - node 怎么更新 state
            - edge 怎么连接步骤
            """
        ),
        code(
            """
            from typing_extensions import TypedDict
            from langgraph.graph import StateGraph, START, END


            class LessonState(TypedDict):
                topic: str
                outline: list[str]
                draft: str
            """
        ),
        code(
            """
            def plan_lesson(state: LessonState):
                return {
                    "outline": [
                        f"What problem does {state['topic']} solve?",
                        f"What are the core primitives in {state['topic']}?",
                    ]
                }


            def write_draft(state: LessonState):
                return {
                    "draft": "\\n".join(f"- {item}" for item in state["outline"])
                }
            """
        ),
        code(
            """
            builder = StateGraph(LessonState)
            builder.add_node("plan_lesson", plan_lesson)
            builder.add_node("write_draft", write_draft)
            builder.add_edge(START, "plan_lesson")
            builder.add_edge("plan_lesson", "write_draft")
            builder.add_edge("write_draft", END)

            graph = builder.compile()
            graph.invoke({"topic": "LangGraph", "outline": [], "draft": ""})
            """
        ),
        md(
            """
            ## 看完整代码

            真正可运行的示例已经放在：

            `src/framework_course/basic_graph.py`
            """
        ),
        code(
            """
            from pathlib import Path

            path = Path("/Users/siji/Desktop/AI/agent-frameworks/src/framework_course/basic_graph.py")
            print(path)
            print(path.read_text()[:1400])
            """
        ),
        md(
            """
            ## 本课工程直觉

            1. **先用确定性 workflow 学 LangGraph，比一上来就接 LLM 更稳。**
            2. **LangGraph 首先是 workflow framework，其次才是 agent framework。**
            3. **当你能看懂最小 StateGraph，后面接 tools / LLM 就会顺很多。**
            """
        ),
    ],
)

write_notebook(
    "framework_04_langgraph_tool_agent.ipynb",
    [
        md(
            """
            # Framework 第 04 课：用 LangGraph 写一个带工具调用的 Agent

            这一课把你前面学过的 tool use，真正接进 LangGraph。

            我们会用三个重要组件：

            - `ChatOpenAI`：连本地 OpenAI 兼容模型
            - `ToolNode`：执行工具
            - `tools_condition`：根据模型有没有产生 tool calls 来路由
            """
        ),
        code(
            """
            from langchain_core.tools import tool


            @tool
            def add(a: int, b: int) -> int:
                \"\"\"Add two integers.\"\"\"
                return a + b
            """
        ),
        code(
            """
            from langgraph.graph import START, MessagesState, StateGraph
            from langgraph.prebuilt import ToolNode, tools_condition
            from framework_course.config import make_chat_model

            model = make_chat_model().bind_tools([add])
            """
        ),
        code(
            """
            from langchain_core.messages import SystemMessage


            def call_model(state: MessagesState):
                response = model.invoke(
                    [SystemMessage(content="Use tools when calculation is helpful.")] + state["messages"]
                )
                return {"messages": [response]}
            """
        ),
        code(
            """
            builder = StateGraph(MessagesState)
            builder.add_node("llm", call_model)
            builder.add_node("tools", ToolNode([add]))
            builder.add_edge(START, "llm")
            builder.add_conditional_edges("llm", tools_condition)
            builder.add_edge("tools", "llm")
            graph = builder.compile()
            """
        ),
        md(
            """
            ## 看完整代码

            配套实现已经放在：

            `src/framework_course/calculator_agent.py`
            """
        ),
        code(
            """
            from pathlib import Path

            path = Path("/Users/siji/Desktop/AI/agent-frameworks/src/framework_course/calculator_agent.py")
            print(path)
            print(path.read_text()[:2200])
            """
        ),
        md(
            """
            ## 本课工程直觉

            1. **LangGraph 里的 tool-calling agent，本质上仍然是“模型节点 + 工具节点 + 条件路由”。**
            2. **`ToolNode` 是非常关键的预制积木，它帮你省掉了很多重复执行逻辑。**
            3. **LangGraph 的价值，不是隐藏 agent loop，而是让它结构化。**
            """
        ),
    ],
)

write_notebook(
    "framework_05_persistence_and_memory.ipynb",
    [
        md(
            """
            # Framework 第 05 课：Persistence、Thread、Memory，LangGraph 为什么适合长流程

            这是 LangGraph 非常有辨识度的一课。

            官方文档里很强调的一点是：

            **LangGraph 很关注 durable execution 和 state persistence。**
            """
        ),
        md(
            """
            ## 1. Thread 是什么

            在 LangGraph 的 persistence 语境里，`thread_id` 很重要。

            它可以粗略理解成：

            - 一条会话
            - 一条执行轨迹
            - 一组可恢复的状态历史
            """
        ),
        code(
            """
            from langgraph.checkpoint.memory import InMemorySaver

            checkpointer = InMemorySaver()
            checkpointer
            """
        ),
        md(
            """
            ## 2. 为什么 checkpointer 是关键

            官方文档明确提到，checkpointer 支撑这些能力：

            - human-in-the-loop
            - memory
            - time travel debugging
            - fault tolerance
            """
        ),
        code(
            """
            config = {"configurable": {"thread_id": "lesson-1"}}
            config
            """
        ),
        md(
            """
            ## 3. 看完整示例

            配套代码已经放在：

            `src/framework_course/persistence_demo.py`

            这个脚本会用同一个 `thread_id` 连续调用 graph，让你看到“同一条线程”的上下文延续。
            """
        ),
        code(
            """
            from pathlib import Path

            path = Path("/Users/siji/Desktop/AI/agent-frameworks/src/framework_course/persistence_demo.py")
            print(path)
            print(path.read_text()[:1800])
            """
        ),
        md(
            """
            ## 本课工程直觉

            1. **LangGraph 的一个核心价值，不只是编排，而是可持久化的编排。**
            2. **`thread_id` 是理解 LangGraph memory / HITL / resume 的关键钥匙。**
            3. **当 agent 需要跨多轮或长任务执行时，persistence 就会从“高级功能”变成“基础设施”。**
            """
        ),
    ],
)

write_notebook(
    "framework_06_human_in_the_loop.ipynb",
    [
        md(
            """
            # Framework 第 06 课：Human-in-the-Loop，LangGraph 怎么暂停、审核、再恢复

            前面你已经理解过 HITL 的概念。

            在 LangGraph / LangChain 生态里，官方现在把这件事讲得很明确：

            - 当模型提议一个高风险工具调用
            - 系统可以发出 interrupt
            - graph 暂停
            - 人做 approve / edit / reject
            - 然后再恢复执行
            """
        ),
        md(
            """
            ## 1. 为什么这和 persistence 强相关

            因为暂停之后，系统必须记得：

            - 停在了哪一步
            - 当前 state 是什么
            - 接下来恢复时该从哪里继续

            所以 HITL 和 checkpointer 是天然绑定的。
            """
        ),
        md(
            """
            ## 2. 官方文档里的三个典型决策

            LangChain 的 HITL 文档里，常见的人类决策包括：

            - `approve`
            - `edit`
            - `reject`

            这三个动作其实非常有代表性，因为它们覆盖了大部分高风险 agent 场景。
            """
        ),
        md(
            """
            ## 3. 一个实用心智模型

            你可以把 HITL 看成：

            - 普通节点负责自动推进
            - 某些关键节点前面插入“人工闸门”

            这不是补丁，而是 workflow 设计的一部分。
            """
        ),
        md(
            """
            ## 本课工程直觉

            1. **LangGraph 的 HITL 不是临时暂停按钮，而是状态化、可恢复的工作流能力。**
            2. **审批点应该集中在高风险动作前，而不是把所有步骤都变成人工确认。**
            3. **当你以后做真实 agent 产品时，HITL 会是框架价值特别明显的一层。**
            """
        ),
    ],
)

write_notebook(
    "framework_07_streaming_and_debugging.ipynb",
    [
        md(
            """
            # Framework 第 07 课：Streaming、Tracing、Debugging，框架为什么更适合做系统

            当你从 demo 走向系统，最先冒出来的问题通常不是“能不能再多加一个工具”，而是：

            - 它在做什么
            - 卡在哪
            - 为什么慢
            - 哪一步错了

            这时 framework 的价值会再次放大。
            """
        ),
        md(
            """
            ## 1. Streaming

            LangGraph 很适合做 streaming，因为图结构天然有“步骤边界”。

            这意味着你不只是能流式显示 token，还能流式显示：

            - 当前节点
            - 中间状态
            - 工具进度
            """
        ),
        md(
            """
            ## 2. Debugging

            如果 agent 是一张图，你调试时就比“黑盒循环”更容易回答：

            - 现在在哪个节点
            - 上一个节点写了什么 state
            - 为什么走到了这条边
            """
        ),
        md(
            """
            ## 3. 为什么这对创新重要

            你以后如果想做框架层或产品层创新，很多空间都在这里：

            - trace 可视化
            - step replay
            - 更好的中间态呈现
            - 更好的 graph debugging 体验
            """
        ),
        md(
            """
            ## 本课工程直觉

            1. **框架的重要价值之一，是把 agent 从黑盒循环变成更可观察的系统。**
            2. **Streaming 和 debugging 不是边角能力，而是 agent 工程化的核心。**
            3. **当系统复杂度上来以后，可观测性往往比“再多一个工具”更重要。**
            """
        ),
    ],
)

write_notebook(
    "framework_08_framework_tradeoffs.ipynb",
    [
        md(
            """
            # Framework 第 08 课：什么时候该用 LangGraph，什么时候不该

            学完一门框架，最重要的并不是“以后所有东西都用它”，而是：

            > 什么时候它真的合适。
            """
        ),
        md(
            """
            ## 1. 适合 LangGraph 的场景

            这些场景通常很适合：

            - 多步、带分支的 workflow
            - 需要持久化 state
            - 需要 HITL / resume
            - 需要长期维护 agent 流程
            - 需要更强的 routing / orchestration 控制
            """
        ),
        md(
            """
            ## 2. 不一定要用 LangGraph 的场景

            这些场景未必需要它：

            - 只有一两步的简单 tool loop
            - 很轻的 demo
            - 只是做一个单轮 function calling 包装
            - 你暂时不需要 persistence / branching / HITL
            """
        ),
        md(
            """
            ## 3. 和你前面学的内容怎么衔接

            你可以这样理解：

            - 纯 Python loop：最适合学原理
            - MCP：最适合标准化接工具与资源
            - LangGraph：最适合把复杂 agent workflow 系统化
            """
        ),
        md(
            """
            ## 4. 接下来最自然的方向

            如果这套课学完，你下一步最自然的路线是：

            - 用 LangGraph 复写你之前手写过的一个 agent
            - 再把 MCP server 接到 LangGraph agent 里
            - 再开始做一个复杂项目
            """
        ),
        md(
            """
            ## 本课工程直觉

            1. **LangGraph 不是为了替代你前面学的原理，而是为了把原理变成可维护系统。**
            2. **框架的最佳使用时机，通常是复杂度开始稳定存在的时候。**
            3. **真正成熟的工程判断，不是“会不会用框架”，而是“什么时候值得用框架”。**
            """
        ),
    ],
)
