# StudySprint — AI Study Planner Agent

## What it does
StudySprint helps a student organize repetitive study planning. It reads a sample deadline list and weekly availability, asks an LLM to decide which tools to call, then returns a weekly plan.

## How it meets the assignment requirements
- **LLM brain:** Groq (default) or OpenAI through the OpenAI-compatible Python client.
- **Three custom Python tools:** `read_deadlines()`, `check_free_time()`, and `save_weekly_plan()`.
- **Think–act–observe loop:** the `run_agent()` function asks the LLM for a JSON action, runs the selected read tool, sends the observation back to the LLM, and repeats.
- **Step limit:** maximum of 6 LLM decisions per run.
- **Human approval:** saving the plan is disabled until the user checks the approval box. The agent cannot save by itself.
- **Printed/visible log:** each step shows the thought, action, and tool observation in the app.

## Requirements
- Python 3.10+
- A Groq API key (free-tier availability and limits depend on Groq) or an OpenAI API key.

## Run on Windows
1. Extract the ZIP folder.
2. Open the extracted folder in VS Code.
3. Open the terminal in that folder.
4. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

5. Install packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

6. Copy `.env.example` to `.env` and paste your own API key after `GROQ_API_KEY=`. Keep `.env` private. Alternatively, enter the key in the app sidebar for the current session.
7. Start the app:

   ```powershell
   streamlit run app.py
   ```

8. Open the local URL shown in the terminal (normally `http://localhost:8501`).
9. Click **Run StudySprint agent**. Review the proposed plan and step log.
10. Tick the approval checkbox, then click **Save approved plan** to save the Markdown plan under `output/`.

## Change the sample data
Edit `data/deadlines.csv` and `data/availability.csv` using the same column headings. The included dates are illustrative sample data; replace them with your real deadlines and available hours before recording your demo.

## Safety
The agent only reads the two CSV files automatically. Writing a plan is a state-changing action and requires explicit approval. The API key is not included in this ZIP. Never upload your `.env` file to GitHub or include it in a submission ZIP.

## Demo video (2–3 minutes)
Record your screen while:
1. Showing the two sample CSV files.
2. Running the agent and explaining the THINK, ACT and OBSERVE log.
3. Showing the generated plan.
4. Pointing out that Save is unavailable until you tick the human approval checkbox.
5. Approving the save and showing the saved file in `output/`.

## Submission checklist
- [ ] Replace sample data with your own realistic data.
- [ ] Add your API key locally in `.env` (do not submit the real `.env`).
- [ ] Run the app successfully and record a 2–3 minute demo video.
- [ ] Review and personalize `REFLECTION.md`.
- [ ] Submit this ZIP with your demo video and reflection as required by your instructor.


## Google Colab notebook
The ZIP also includes `StudySprint_AI_Agent_Colab.ipynb`.
1. Open https://colab.research.google.com/
2. Choose **File → Upload notebook** and select the `.ipynb` file from this ZIP.
3. Run the notebook cells from top to bottom.
4. When prompted, paste your Groq API key. The input is hidden and the key is not saved in the notebook.
5. Customize the sample CSV data before recording your demo.
