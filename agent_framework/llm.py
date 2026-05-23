"""MiMo LLM client wrapper with OpenAI-compatible API."""

from __future__ import annotations

import json
import logging
from typing import Any, Optional

from openai import OpenAI

logger = logging.getLogger(__name__)

DEFAULT_API_URL = "https://opengateway.gitlawb.com/v1/xiaomi-mimo"
DEFAULT_MODEL = "xiaomi-mimo"


class MiMoLLM:
    """Wrapper around MiMo LLM using the OpenAI-compatible API."""

    def __init__(self, api_url: str = DEFAULT_API_URL, model: str = DEFAULT_MODEL):
        self.client = OpenAI(base_url=api_url, api_key="not-needed")
        self.model = model

    def chat(self, messages: list[dict[str, str]], temperature: float = 0.3,
             max_tokens: int = 2048, tools: list[dict] | None = None) -> dict:
        """Send a chat completion request.
        
        Returns the full response message dict.
        """
        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        try:
            response = self.client.chat.completions.create(**kwargs)
            message = response.choices[0].message

            result: dict[str, Any] = {"role": "assistant", "content": message.content or ""}

            if message.tool_calls:
                result["tool_calls"] = []
                for tc in message.tool_calls:
                    result["tool_calls"].append({
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    })

            return result

        except Exception as e:
            logger.error("LLM request failed: %s", e)
            return {"role": "assistant", "content": f"Error: {e}"}

    def plan(self, task: str, available_tools: list[str],
             context: str = "") -> list[str]:
        """Generate a step-by-step plan for a task."""
        tool_list = ", ".join(available_tools) if available_tools else "none"
        context_block = f"\n\nContext from memory:\n{context}" if context else ""

        prompt = f"""You are a planning agent. Break the following task into clear, actionable steps.
Each step should be specific and indicate which tool to use if applicable.

Available tools: {tool_list}
Task: {task}{context_block}

Respond with a JSON array of steps:
["Step 1: ...", "Step 2: ...", ...]

Be concise. Maximum 8 steps."""

        messages = [
            {"role": "system", "content": "You are a precise planning assistant. Respond only in valid JSON."},
            {"role": "user", "content": prompt},
        ]

        response = self.chat(messages, temperature=0.2)
        content = response.get("content", "")

        try:
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            return json.loads(content)
        except (json.JSONDecodeError, IndexError):
            # Fallback: split by newlines
            lines = [l.strip() for l in content.split("\n") if l.strip() and not l.strip().startswith("[")]
            return lines if lines else [f"Execute task: {task}"]

    def close(self) -> None:
        self.client.close()
