
import json
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
from google import genai
from google.genai import types

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DEADLINES_FILE = DATA_DIR / "deadlines.csv"
AVAILABILITY_FILE = DATA_DIR / "availability.csv"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="StudySprint AI Planner", page_icon="📚", layout="wide")
st.title("📚 StudySprint — AI Study Planner")
st.caption("An AI agent that creates a practical weekly study plan.")

# Gemini configuration
api_key = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
model = st.secrets.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

if not api_key:
    st.error("Gemini API key is missing. Add GEMINI_API_KEY in Streamlit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)

# Check CSV files
if not DEADLINES_FILE.exists() or not AVAILABILITY_FILE.exists():
    st.error("CSV files not found. Please upload deadlines.csv and availability.csv inside the data folder.")
    st.stop()

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Student deadlines")
    st.dataframe(pd.read_csv(DEADLINES_FILE), use_container_width=True, hide_index=True)

with col2:
    st.subheader("2. Available study time")
    st.dataframe(pd.read_csv(AVAILABILITY_FILE), use_container_width=True, hide_index=True)

task = st.text_area(
    "What should the agent plan?",
    "Create a realistic study plan for my upcoming deadlines. Prioritize urgent tasks and avoid overloading any day."
)

run = st.button("Run StudySprint agent", type="primary", use_container_width=True)

def read_deadlines():
    return pd.read_csv(DEADLINES_FILE).to_dict(orient="records")

def check_free_time():
    return pd.read_csv(AVAILABILITY_FILE).to_dict(orient="records")

def save_weekly_plan(plan_text):
    filename = OUTPUT_DIR / f"weekly_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    filename.write_text(plan_text, encoding="utf-8")
    return {"saved_to": str(filename.relative_to(BASE_DIR))}

TOOLS = {
    "read_deadlines": read_deadlines,
    "check_free_time": check_free_time
}

SYSTEM_PROMPT = """
You are StudySprint, an AI study planning agent.
You must use the available tools to read deadlines and free time before making a plan.
You control the agent through JSON decisions.
Return ONLY JSON with this structure:
{"thought":"short reasoning","action":"read_deadlines or check_free_time or finish","input":{},"final_answer":""}
Use one tool at a time. When both tools have been used, finish with a practical weekly plan.
Never invent deadlines or availability.
"""

def ask_gemini(messages):
    response = client.models.generate_content(
        model=model,
        contents=json.dumps(messages),
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
            response_mime_type="application/json"
        )
    )
    return json.loads(response.text)

def run_agent(user_task):
    messages = [{"role": "user", "content": user_task}]
    observations = []
    max_steps = 6

    for step in range(max_steps):
        decision = ask_gemini(messages)

        st.markdown(f"### Step {step + 1}")
        st.write("**THOUGHT:**", decision.get("thought", ""))

        action = decision.get("action", "finish")

        if action == "finish":
            answer = decision.get("final_answer", "No plan was generated.")
            st.success("Agent completed its task.")
            st.markdown(answer)
            return answer

        if action not in TOOLS:
            st.error("Agent selected an unknown tool.")
            break

        st.write("**ACTION:**", action)
        result = TOOLS[action]()
        st.write("**OBSERVATION:**", result)

        observations.append({"tool": action, "result": result})
        messages.append({
            "role": "user",
            "content": f"Tool observation: {json.dumps(result)}. Choose the next action or finish."
        })

    st.warning("Agent reached its step limit.")
    return None

if run:
    try:
        plan = run_agent(task)

        if plan:
            st.divider()
            st.subheader("Human approval required")
            approved = st.checkbox("I approve saving this weekly study plan.")

            if st.button("Save approved plan"):
                if approved:
                    result = save_weekly_plan(plan)
                    st.success(f"Plan saved: {result['saved_to']}")
                else:
                    st.warning("Please approve the plan before saving.")

    except Exception as e:
        st.error(f"Agent error: {e}")
