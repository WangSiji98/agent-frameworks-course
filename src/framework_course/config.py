from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


def make_chat_model(temperature: float = 0.0) -> ChatOpenAI:
    return ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "qwen/qwen3.6-35b-a3b"),
        base_url=os.getenv("OPENAI_BASE_URL", "http://10.0.0.63:1234/v1"),
        api_key=os.getenv("OPENAI_API_KEY", "lm-studio"),
        temperature=temperature,
    )
