# Reflection

During development, one challenge was making sure the agent did not jump directly to a final answer without checking the student's actual deadlines and available study hours. A plan created without reading both files could easily schedule too much work or miss an urgent task.

I addressed this by writing a small tool loop in Python. The LLM must choose the `read_deadlines` and `check_free_time` tools, and my code executes those functions and sends their observations back to the model. I also added a maximum of six decisions so the loop cannot continue forever. Another important safety decision was separating plan generation from saving: the agent can propose a plan, but a person must review it and tick an approval checkbox before the save function runs.

The project taught me that an AI agent is more than a chatbot prompt. The Python code controls which tools are available, executes them, checks the step limit, records observations, and keeps the human in control of a state-changing action.

**Before submission:** personalize this reflection with the exact issue you encountered while running your own demo and the fix you applied.
