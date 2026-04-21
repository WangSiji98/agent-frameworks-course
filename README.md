# Agent Frameworks 教程

这套课延续前面 `agent-course-notebooks` 和 `mcp` 课程的风格：少量概念、清晰图景、可直接运行的代码。

这一套课聚焦 **Agent 框架**，目前以 **LangGraph** 为主，因为它最适合把前面你已经学过的这些东西系统化：

- tool use
- 多步循环
- state
- persistence
- human-in-the-loop
- memory
- debugging

课程目标：

- 理解为什么从“手写 agent loop”走到“框架化编排”
- 理解 LangChain、LangGraph、Deep Agents 之间的关系
- 学会 LangGraph 的核心原语：`State`、`Node`、`Edge`、`START`、`END`
- 学会用 LangGraph 写一个确定性 workflow
- 学会用 LangGraph 写一个带工具调用的 agent
- 学会 LangGraph 的 persistence / thread / memory 心智模型
- 理解 human-in-the-loop、streaming、debugging 在框架里的落点

课程文件：

- `framework_01_why_frameworks.ipynb`
- `framework_02_langgraph_primitives.ipynb`
- `framework_03_first_state_graph.ipynb`
- `framework_04_langgraph_tool_agent.ipynb`
- `framework_05_persistence_and_memory.ipynb`
- `framework_06_human_in_the_loop.ipynb`
- `framework_07_streaming_and_debugging.ipynb`
- `framework_08_framework_tradeoffs.ipynb`

配套代码：

- `src/framework_course/config.py`：读取本地 LLM 配置
- `src/framework_course/basic_graph.py`：最小 LangGraph workflow
- `src/framework_course/calculator_agent.py`：LangGraph 工具调用 agent
- `src/framework_course/persistence_demo.py`：thread / checkpoint / memory 演示
- `scripts/generate_notebooks.py`：生成课程 notebooks

## 运行环境

这套课配套的 conda 环境名是 `langgraph`。

激活环境：

```bash
conda activate langgraph
```

如果你想在 Jupyter 中使用它，kernel 名称是 `Python (langgraph)`。

## 配置本地 LLM

课程默认使用你本地 LM Studio 的 OpenAI 兼容接口：

- Base URL: `http://10.0.0.63:1234/v1`
- API Key: `lm-studio`
- Model: `qwen/qwen3.6-35b-a3b`

你可以改 `.env` 或 `.env.example`。

## 快速开始

运行最小 graph：

```bash
conda run -n langgraph python /Users/siji/Desktop/AI/agent-frameworks/src/framework_course/basic_graph.py
```

运行工具 agent：

```bash
conda run -n langgraph python /Users/siji/Desktop/AI/agent-frameworks/src/framework_course/calculator_agent.py
```

运行 persistence 演示：

```bash
conda run -n langgraph python /Users/siji/Desktop/AI/agent-frameworks/src/framework_course/persistence_demo.py
```

## 参考

本课程主要参考官方 LangChain / LangGraph 文档：

- https://docs.langchain.com/oss/python/langgraph/overview
- https://docs.langchain.com/oss/python/langgraph/quickstart
- https://docs.langchain.com/oss/python/langgraph/graph-api
- https://docs.langchain.com/oss/python/langgraph/persistence
- https://docs.langchain.com/oss/python/langgraph/add-memory
- https://docs.langchain.com/oss/python/langchain/human-in-the-loop
