"""The agent loop.

Pattern:
    1. Send messages + tool schemas to the model.
    2. If model returns tool_calls, run them and add results to messages.
    3. Repeat until model stops calling tools (final answer).
"""

import json
import os
from typing import Any

from openai import OpenAI

from agent.prompts import SYSTEM_PROMPT
from agent.tools import TOOL_SCHEMAS, dispatch_tool


MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_TURNS = 15  # safety cap


def _make_client() -> OpenAI:
    return OpenAI(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1",
    )


def run_agent(user_goal: str) -> dict[str, Any]:
    """Run the agent on a user goal. Returns final text + trace of tool calls."""
    client = _make_client()
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_goal},
    ]
    trace: list[dict[str, Any]] = []

    for turn in range(MAX_TURNS):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOL_SCHEMAS,
        )

        msg = response.choices[0].message

        # Log model's text reasoning (if any)
        if msg.content:
            trace.append({"turn": turn, "kind": "thought", "text": msg.content})

        # Did the model call tools?
        if msg.tool_calls:
            # Add assistant's message (with tool calls) to history
            messages.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            })

            # Run each tool and add result
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments)
                trace.append({
                    "turn": turn, "kind": "tool_call",
                    "name": tc.function.name, "input": args,
                })

                result = dispatch_tool(tc.function.name, args)
                trace.append({
                    "turn": turn, "kind": "tool_result",
                    "name": tc.function.name, "result": result,
                })

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result),
                })

            continue  # next turn

        # No tool calls → model is done
        return {"final": msg.content or "", "trace": trace}

    return {"final": "[agent hit MAX_TURNS without finishing]", "trace": trace}