import json
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DEADLINES_FILE = DATA_DIR / "deadlines.csv"
AVAILABILITY_FILE = DATA_DIR / "availability.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="StudySprint AI Planner", page_icon="📚", layout="wide")
st.title("📚 StudySprint — AI Study Planner")
st.caption("A small AI agent that turns student deadlines and available time into a practical weekly plan.")

with st.sidebar:
    st.header("LLM configuration")
    provider = st.selectbox("Provider", ["Groq", "OpenAI"])
    api_key = st.text_input("API key", value=os.getenv("GROQ_API_KEY", "") if provider == "Groq" else os.getenv("OPENAI_API_KEY", ""), type="password")
    model = st.text_input("Model", value=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile") if provider == "Groq" else os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    st.caption("Keys are read from your local .env file or entered here for this session. Never commit a real key.")

if provider == "Groq":
    base_url = "https://api.groq.com/openai/v1"
else:
    base_url = None

col1, col2 = st.columns(2)
with col1:
    st.subheader("1. Student deadlines")
    st.dataframe(pd.read_csv(DEADLINES_FILE), use_container_width=True, hide_index=True)
with col2:
    st.subheader("2. Available study time")
    st.dataframe(pd.read_csv(AVAILABILITY_FILE), use_container_width=True, hide_index=True)

task = st.text_area("What should the agent plan?", "Create a realistic study plan for my upcoming deadlines. Prioritize urgent tasks and avoid overloading any day.", height=90)
run = st.button("Run StudySprint agent", type="primary", use_container_width=True)

def read_deadlines():
    """Tool 1: Read assignment/exam deadlines from the CSV file."""
    df = pd.read_csv(DEADLINES_FILE)
    return df.to_dict(orient="records")

def check_free_time():
    """Tool 2: Read the student's available study hours for each day."""
    df = pd.read_csv(AVAILABILITY_FILE)
    return df.to_dict(orient="records")

def save_weekly_plan(plan_text):
    """Tool 3: Save the proposed plan after explicit human approval."""
    filename = OUTPUT_DIR / f"weekly_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    filename.write_text(plan_text, encoding="utf-8")
    return {"saved_to": str(filename.relative_to(BASE_DIR))}

TOOLS = {
    "read_deadlines": read_deadlines,
    "check_free_time": check_free_time,
}

SYSTEM_PROMPT = """You are StudySprint, a careful study-planning agent.
You must work using the tools and the think-act-observe loop.
At each turn return ONLY valid JSON with this exact shape:
{"thought":"brief explanation of next step","action":"read_deadlines | check_free_time | finish","arguments":{},"final_answer":""}
Call read_deadlines and check_free_time before finishing. Use realistic hours and respect the available hours.
Do not claim that a plan has been saved. Saving is a separate human-approved action.
When finished, action must be finish and final_answer must contain a clear weekly plan in Markdown.
Never invent deadlines or availability. If the data is insufficient, state the limitation.
"""

def call_llm(client, messages):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)

def run_agent(user_task):
    if not api_key:
        st.error("No API key found. Add GROQ_API_KEY to .env or enter it in the sidebar.")
        return None
    client = OpenAI(api_key=api_key, base_url=base_url)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_task},
    ]
    logs = []
    final_plan = None
    max_steps = 6

    for step in range(1, max_steps + 1):
        st.markdown(f"**Step {step}/{max_steps} — THINK**")
        try:
            decision = call_llm(client, messages)
        except Exception as exc:
            st.error(f"LLM request failed: {exc}")
            return None

        thought = str(decision.get("thought", "No explanation provided."))
        action = decision.get("action", "")
        args = decision.get("arguments", {}) or {}
        st.write("Agent thought:", thought)
        st.write("Chosen action:", action)

        if action == "finish":
            final_plan = str(decision.get("final_answer", "")).strip()
            logs.append({"step": step, "thought": thought, "action": action, "observation": "Agent produced a plan."})
            break
        elif action in TOOLS:
            st.markdown("**ACT**")
            try:
                observation = TOOLS[action]()
            except Exception as exc:
                observation = {"error": str(exc)}
            st.markdown("**OBSERVE**")
            st.write(observation)
            logs.append({"step": step, "thought": thought, "action": action, "observation": observation})
            messages.append({"role": "assistant", "content": json.dumps(decision)})
            messages.append({"role": "user", "content": f"Tool result for {action}: {json.dumps(observation)}. Continue the loop."})
        else:
            st.warning("Agent selected an invalid action. Stopping safely.")
            logs.append({"step": step, "thought": thought, "action": action, "observation": "Invalid action; stopped."})
            break
    else:
        st.warning(f"Step limit ({max_steps}) reached. The agent stopped to prevent an endless loop.")

    st.session_state["agent_logs"] = logs
    return final_plan

if run:
    st.session_state.pop("proposed_plan", None)
    with st.spinner("Agent is thinking and using its tools..."):
        plan = run_agent(task)
    if plan:
        st.session_state["proposed_plan"] = plan

if "proposed_plan" in st.session_state:
    st.subheader("3. Proposed weekly plan")
    st.markdown(st.session_state["proposed_plan"])
    st.warning("Human approval required: saving changes a file. Review the plan before approving.")
    approved = st.checkbox("I reviewed this plan and approve saving it.")
    if st.button("Save approved plan", disabled=not approved):
        result = save_weekly_plan(st.session_state["proposed_plan"])
        st.success(f"Plan saved to {result['saved_to']}")

if "agent_logs" in st.session_state:
    st.subheader("4. Agent step log")
    st.json(st.session_state["agent_logs"])
