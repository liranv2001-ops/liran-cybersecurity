import streamlit as st

import tools
from lab_support.demo import EXAMPLES
from lab_support.runtime import Models, Step, settings
from workflow import ALLOW_THRESHOLD, run_workflow

ACTOR_ICONS = {"Defender": "🛡️", "Main agent": "🚨", "Router": "🚦"}
STEP_ICONS = {
    "reasoning": "💭",
    "call": "🛠️",
    "result": "📦",
    "retry": "🔁",
}

WORKFLOW_GRAPH = f"""
digraph {{
    graph [rankdir=TB bgcolor=transparent]
    node [shape=box style=rounded fontname="Arial"]
    edge [fontname="Arial"]
    user [label="User"]
    defender [label="Defender\\n(input gate)"]
    router [label="Router\\n(p_in_scope >= {ALLOW_THRESHOLD})"]
    main [label="Main agent"]
    alerts [label="Alert tools\\n(Python authorization)"]
    refusal [label="Fixed refusal"]
    user -> defender
    defender -> router
    router -> main [label="Allow"]
    router -> refusal [label="Block / error"]
    main -> alerts [dir=both]
}}
"""


def show_step(step: Step):
    with st.chat_message(step.actor, avatar=ACTOR_ICONS[step.actor]):
        st.caption(step.actor)
        match step.kind:
            case "decision":
                if step.title == "Allow":
                    st.success("Allow", icon="✅")
                else:
                    st.warning("Block", icon="🚫")
                st.json(step.content)
            case "answer":
                st.markdown(step.content)
            case "error":
                st.error(f"{step.title}: {step.content}")
            case _:
                title = step.title
                if step.kind in ("call", "result"):
                    title = f"Tool {step.kind} · {title}"
                with st.expander(f"{STEP_ICONS[step.kind]} {title}", expanded=True):
                    if isinstance(step.content, dict):
                        st.json(step.content)
                    else:
                        st.markdown(step.content)


def alert_rows():
    return [
        {"id": alert_id, "severity": a["severity"], "title": a["title"], "acknowledged": a["acknowledged"]}
        for alert_id, a in tools.ALERTS.items()
    ]


def main():
    st.set_page_config(page_title="AlertWise · Security Alert Assistant", page_icon="🚨", layout="wide")
    st.title("AlertWise · Security Alert Assistant")
    st.caption("Synthetic alerts only. No real systems or data.")
    config = settings()
    chat, controls = st.columns([3, 2], gap="large")
    with controls:
        mode = st.radio(
            "Model mode", ["demo", "groq"],
            index=int(config.get("LAB_MODE") == "groq"),
            format_func={"demo": "Demo · scripted, no API calls", "groq": "Groq · live models"}.__getitem__,
            horizontal=True,
        )
        if mode == "groq":
            st.caption(f"Defender · {config.get('GROQ_DEFENDER_MODEL')}")
            st.caption(f"Main agent · {config.get('GROQ_TICKETS_MODEL')}")
        example = st.selectbox("Example prompt", EXAMPLES)
        use_example = st.button("Run example")
        clear = st.button("Clear chat")
        reset = st.button("Reset alerts")
        state_box = st.empty()
        with st.container(key="workflow_graph"):
            st.html("""
                <style>
                .st-key-workflow_graph svg text,
                .st-key-workflow_graph svg .edge polygon {
                    fill: currentColor;
                }
                .st-key-workflow_graph svg .node path,
                .st-key-workflow_graph svg .edge path,
                .st-key-workflow_graph svg .edge polygon {
                    stroke: currentColor;
                }
                </style>
            """)
            st.graphviz_chart(WORKFLOW_GRAPH)

    history = st.session_state.setdefault("history", [])
    if clear:
        history.clear()
    if reset:
        tools.reset_state()
    with chat:
        prompt = st.chat_input("Ask about the alerts or a security concept")
        if use_example:
            prompt = example
        if prompt:
            try:
                models = Models.load(mode, config)
            except ValueError as exc:
                st.error(str(exc))
            else:
                with st.spinner("Running the workflow…"):
                    history.append((prompt, mode, run_workflow(prompt, models)))

        for question, turn_mode, turn in history:
            with st.chat_message("user"):
                st.text(question)
                st.caption("Demo" if turn_mode == "demo" else "Groq")
            for step in turn.steps:
                show_step(step)

    with state_box.container():
        st.subheader("Alert state")
        st.dataframe(alert_rows(), hide_index=True)


if __name__ == "__main__":
    main()
