# 2–3 minute demo video script

**0:00–0:20 — Introduce the problem**
“Students repeatedly check deadlines and available time to make study plans. StudySprint automates the planning part while keeping the student in control.”

**0:20–0:40 — Show the data**
Open `data/deadlines.csv` and `data/availability.csv`. Explain that these are realistic example records and can be replaced with your own.

**0:40–1:40 — Run the agent**
Start the app and click **Run StudySprint agent**. Explain the visible loop:
- THINK: the LLM decides what information it needs.
- ACT: Python runs one of the tools you wrote.
- OBSERVE: the tool result is displayed and returned to the LLM.
Show that it reads deadlines and free hours before producing a plan.

**1:40–2:20 — Human approval**
Show the proposed plan. Explain that saving changes a file, so the agent cannot do it automatically. Tick the approval checkbox and save the plan.

**2:20–2:40 — Wrap up**
Point to the saved Markdown file and mention the six-step safety limit and visible step log.
