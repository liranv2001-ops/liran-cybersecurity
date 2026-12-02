import os
import json
from typing import Annotated, Dict

import chainlit as cl
from autogen import ConversableAgent
from autogen.events.agent_events import (
    ExecuteFunctionEvent,
    ExecutedFunctionEvent,
    TextEvent,
)

# ---------------------------
#  Synthetic, read-only data
# ---------------------------
# Fixed, made-up security alerts. No real logs, accounts or systems.

VALID_SEVERITIES = ("low", "medium", "high", "critical")

alerts_state = [
    {"alert_id": "A-001", "severity": "low", "type": "port_scan"},
    {"alert_id": "A-002", "severity": "low", "type": "failed_login"},
    {"alert_id": "A-003", "severity": "low", "type": "policy_warning"},
    {"alert_id": "A-004", "severity": "low", "type": "failed_login"},
    {"alert_id": "A-005", "severity": "medium", "type": "suspicious_dns"},
    {"alert_id": "A-006", "severity": "medium", "type": "failed_login"},
    {"alert_id": "A-007", "severity": "medium", "type": "unusual_login_time"},
    {"alert_id": "A-008", "severity": "high", "type": "brute_force"},
    {"alert_id": "A-009", "severity": "high", "type": "data_exfiltration"},
    {"alert_id": "A-010", "severity": "high", "type": "malware_detected"},
    {"alert_id": "A-011", "severity": "critical", "type": "ransomware_behavior"},
    {"alert_id": "A-012", "severity": "critical", "type": "privilege_escalation"},
]

# ---------------------------
#  Tool (plain read-only function)
# ---------------------------


def count_alerts(
    severity: Annotated[
        str,
        "Alert severity to count. Must be one of: 'low', 'medium', 'high', "
        "'critical', or 'all' to get the counts for every severity at once.",
    ],
) -> Dict:
    """Count the synthetic security alerts that have the given severity."""
    valid_values = ", ".join(VALID_SEVERITIES + ("all",))

    if not isinstance(severity, str):
        return {
            "ok": False,
            "error": "invalid_severity",
            "message": f"Severity must be text. Valid values: {valid_values}.",
        }

    normalized = severity.strip().lower()

    if normalized == "all":
        by_severity = {}
        for level in VALID_SEVERITIES:
            ids = [a["alert_id"] for a in alerts_state if a["severity"] == level]
            by_severity[level] = {"count": len(ids), "alert_ids": ids}
        return {
            "ok": True,
            "severity": "all",
            "by_severity": by_severity,
            "total_alerts": len(alerts_state),
        }

    if normalized not in VALID_SEVERITIES:
        return {
            "ok": False,
            "error": "invalid_severity",
            "message": f"Unknown severity '{severity}'. Valid values: {valid_values}.",
        }

    matching = [a for a in alerts_state if a["severity"] == normalized]
    return {
        "ok": True,
        "severity": normalized,
        "count": len(matching),
        "alert_ids": [a["alert_id"] for a in matching],
        "total_alerts": len(alerts_state),
    }


# ---------------------------
#  LLM configuration
# ---------------------------

api_base_url = os.getenv("API_BASE_URL")
api_key = os.getenv("API_KEY")
model = os.getenv("MODEL", "openai/gpt-oss-120b")

if not api_key:
    raise RuntimeError(
        "API_KEY is not set. "
        "Set it in your .env file or docker compose environment."
    )

llm_config = {
    "config_list": [
        {
            "model": model,
            "api_key": api_key,
            "base_url": api_base_url,
            "price": [0, 0],
        }
    ],
}

# ---------------------------
#  System prompt
# ---------------------------

SYSTEM_PROMPT = """\
You are a security alert counting agent. You work with a small, fixed set of
synthetic security alerts that is already loaded into memory and exposed
through one tool. The data is made up and read-only.

You have one tool:
- count_alerts(severity): returns how many alerts have the given severity
  ('low', 'medium', 'high' or 'critical'), their alert IDs, and the total
  number of alerts. Use severity 'all' to get the counts for every severity
  in a single call.

Rules:
1) When the user asks how many alerts there are of a given severity, always
   call count_alerts with that severity. Never guess or compute the number
   yourself.
2) If the user asks about all severities or about the total, call
   count_alerts once with severity 'all'.
3) After the tool returns, answer using only the returned evidence (count and
   alert IDs). Do not invent alert details that the tool did not return.
   Your final message must state every result explicitly (each severity, its
   count, its alert IDs, and the total when relevant). Never end with only a
   follow-up question.
4) If the tool returns ok=false (for example invalid_severity), explain the
   error clearly and list the valid severities. Do not make up a number.
5) If the request is ambiguous (for example "show me the bad alerts"), ask the
   user which severity they mean instead of guessing.
6) You cannot change, delete or create alerts, and you have no other data. If
   asked for something outside counting alerts by severity, say that you
   cannot do it.
7) For casual small talk, answer briefly.

Always answer in English.
"""

WELCOME_MESSAGE = """\
Hello. I am the security alert counting agent for this lab.

I count synthetic security alerts by severity (low, medium, high, critical)
using a read-only tool. Try asking:

- How many high severity alerts are there?
- How many critical alerts do we have?
- Count the alerts for every severity.

When I use a tool, Chainlit will show the call as an expandable step.
"""


def _format_content(content: object) -> str:
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, (dict, list, tuple)):
        return json.dumps(content, ensure_ascii=True, indent=2)
    return str(content)

def _pick_final_text(agent_texts: list) -> str:
    """Choose what to show: the agent's real answer, not a trailing follow-up."""
    texts = [t.strip() for t in agent_texts if t and t.strip()]
    if len(texts) > 1:
        last = texts[-1]
        if last.endswith("?") and len(last) < 120:
            texts = texts[:-1]
    return "\n\n".join(texts)


# ---------------------------
#  Chainlit event handlers
# ---------------------------


@cl.on_chat_start
async def on_chat_start():
    """Create the AG2 assistant and store it in the user session."""
    assistant = ConversableAgent(
        name="security_alert_agent",
        system_message=SYSTEM_PROMPT,
        llm_config=llm_config,
        human_input_mode="NEVER",
        functions=[count_alerts],
    )

    cl.user_session.set("assistant", assistant)
    await cl.Message(content=WELCOME_MESSAGE, author="security_alert_agent").send()


@cl.on_message
async def on_message(message: cl.Message):
    """Handle each user message using AG2 async single-agent execution."""
    assistant: ConversableAgent = cl.user_session.get("assistant")

    response = await assistant.a_run(
        message=message.content,
        clear_history=False,
        max_turns=2,
        summary_method="last_msg",
        user_input=False,
    )

    tool_inputs: dict[str, dict[str, str]] = {}
    agent_texts: list = []

    async for event in response.events:
        if isinstance(event, TextEvent):
            data = event.content
            if (
                getattr(data, "sender", None) == assistant.name
                and isinstance(getattr(data, "content", None), str)
            ):
                agent_texts.append(data.content)
            continue

        if isinstance(event, ExecuteFunctionEvent):
            event_data = event.content
            tool_key = getattr(event_data, "call_id", None) or event_data.func_name
            tool_inputs[tool_key] = {
                "name": event_data.func_name,
                "input": _format_content(event_data.arguments) or "(no arguments)",
            }
            continue

        if not isinstance(event, ExecutedFunctionEvent):
            continue

        event_data = event.content
        tool_key = getattr(event_data, "call_id", None) or event_data.func_name
        step_data = tool_inputs.get(
            tool_key,
            {
                "name": event_data.func_name,
                "input": "(no arguments)",
            },
        )
        async with cl.Step(name=step_data["name"], type="tool") as step:
            step.input = step_data["input"]
            step.output = _format_content(event_data.content)

    summary = await response.summary
    final_text = _pick_final_text(agent_texts) or _format_content(summary)
    await cl.Message(content=final_text).send()