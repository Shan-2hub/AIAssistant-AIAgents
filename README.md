# Topic 1 — From AI Assistants to AI Agents

A single Python project implementing the six tasks in the supplied 10-page hands-on assessment. The project stays within the requested scope.

## Requirements and setup

- Python 3.10+
- Optional: `OPENAI_API_KEY` for live model-driven tool selection. A local deterministic mode is included so the project can be run and tested without an API key.
- No API keys are stored in this repository.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Optional live model configuration: create a `.env` file in the project root with `OPENAI_API_KEY=your_key` and `OPENAI_MODEL=gpt-4o-mini`. The application loads it automatically using python-dotenv. Keep `.env` private; it is excluded by `.gitignore`.

## Run each task

```bash
python assistant.py
python -c "from tools import describe_tools; print(describe_tools())"
pytest -q
python agent.py
python scenario.py
```

For Task 4, store a fact with `python -c "from memory import remember; print(remember('project_deadline','2026-12-30'))"` and, in a new process, retrieve it with `python -c "from memory import recall; print(recall('project_deadline'))"`. The agent also exposes `remember` and `recall` as registered tools.

For Task 6, run `python scenario.py` and enter `y` at the confirmation prompt to create `routing.csv`. The scenario reads `data/tickets.json`, classifies tickets as billing, bug, or how-to, and escalates tickets mentioning outage.

## Evidence and files

- `assistant.py`: Task 1 stateless baseline.
- `tools.py`: registered tools, required argument schemas, safe AST calculator.
- `agent.py`: strict JSON decision loop, tool dispatch, observations, termination and trace snapshots.
- `memory.py`: persistent JSON facts and replay snapshots.
- `guards.py`: retries, timeouts and schema checks.
- `scenario.py`: selected Scenario B.
- `tests/`: unit and agent-loop tests.
- `traces/`: sample structured traces and execution evidence.
- `notes.txt`, `data/tickets.json`: assessment inputs.
- `routing.csv`: generated scenario artefact after approval.

## Important implementation notes

When `OPENAI_API_KEY` is set, the agent uses the configured chat model with JSON response mode; tool selection is model-driven. Without a key, a deterministic offline policy exercises the same registered tool loop for reproducible local testing. This fallback is not represented as an LLM decision. Writes require both the tool's `approved=true` argument and the run's explicit approval flag. The support scenario asks for approval interactively. The calculator accepts only numeric constants and allowlisted arithmetic AST nodes; it never calls `eval`.

## Task 1 comparison

The Task 1 assistant receives one question and returns one completion. It has no file-reading capability, no tool registry, no persistent memory and no control loop, so it cannot inspect `notes.txt` and must acknowledge that limitation. Task 3 receives a goal and repeatedly requests a structured decision, validates the selected action, invokes a registered tool, and appends the observation to its scratchpad. It can therefore read the file, extract the values, calculate their sum and return a result grounded in tool observations. The difference is not merely a better prompt: Task 3 adds action execution, feedback, state within the run and a termination condition. The trace makes each decision and observation inspectable and replayable.

## Reflection (approximately 300 words)

This implementation progresses from a stateless completion to a goal-driven agent. The baseline assistant demonstrates the control condition: it receives only a question and has no way to inspect a local file. The tool layer adds small functions with explicit names, descriptions and required arguments. File access is restricted to the project workspace, and arithmetic is evaluated by walking an allowlisted abstract syntax tree rather than executing arbitrary Python.

The agent uses a strict JSON decision format. Each iteration records the model's thought summary, selected action and arguments, executes the selected tool, and appends the observation to the conversation history. A final action ends the run, while a hard step limit prevents an endless loop. When an API key is configured, the model selects tools. An offline deterministic policy is also provided so that the assessment can be executed in an environment without credentials; this fallback is deliberately identified as a test mode rather than a model response.

Short-term state is represented by the history maintained during a run. Long-term state is stored in `memory.json`, allowing a separate process to recall a fact. Every run writes a JSON snapshot under `traces/`. Robustness controls include model retries with exponential backoff, per-tool timeouts, required-argument validation, unknown-tool rejection and an explicit approval gate for file writes. Secrets are read from environment variables and are not committed.

The selected support-ticket scenario reads a JSON input, classifies tickets into the three requested categories, flags outage-related tickets for escalation and writes a CSV artefact only after confirmation. One limitation is that the offline classifier uses transparent keyword rules; live model-based classification would require a configured model and an appropriately designed scenario prompt. The trace and tests provide reproducible evidence, while the README documents setup and execution. In a live deployment, tool permissions, audit retention and classification quality would need further evaluation, but those additions are outside this assessment's requested scope.
