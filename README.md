# Topic 1 — From AI Assistants to AI Agents

A single Python project implementing the six tasks in the supplied hands-on assessment. The implementation stays within the requested scope.

## Requirements and setup

- Python 3.10+
- Optional: `OPENAI_API_KEY` for live model-driven tool selection.
- Without an API key, a deterministic offline policy exercises the registered tool loop for reproducible testing.
- No API keys are stored in this repository.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

For live model operation, create a local `.env` file in the project root:

```env
OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-4o-mini
```

The application loads this file with python-dotenv. Keep `.env` private; it is excluded by `.gitignore`.

## Run the tasks

```bash
python assistant.py
python -c "from tools import describe_tools; print(describe_tools())"
pytest -q
python agent.py
python scenario.py
```

For Task 4, persist a fact and retrieve it from a separate process:

```bash
python -c "from memory import remember; print(remember('project_deadline','2026-12-30'))"
python -c "from memory import recall; print(recall('project_deadline'))"
```

For Task 6, run `python scenario.py` and enter `y` at the confirmation prompt to create `routing.csv`. The scenario reads `data/tickets.json`, classifies each ticket as billing, bug, or how-to, and escalates tickets mentioning outage.

## Registered tool schemas (Task 2)

The output of `describe_tools()` is:

```text
- read_file(path): Read a UTF-8 text file inside the workspace.
- word_count(text): Count whitespace-separated words.
- calculator(expression): Evaluate arithmetic safely using an AST allowlist.
- remember(key, value): Persist a durable fact in memory.json.
- recall(key): Retrieve a durable fact from memory.json.
- write_file(path, content, approved): Write a workspace file only after explicit approval; approved must be true.
- classify_ticket(text): Classify one support ticket as billing, bug, or how-to.
```

The required Task 2 tools are `read_file`, `word_count`, and `calculator`. The remaining registered tools support memory, approved writing, and the selected scenario. The calculator accepts only numeric constants and allowlisted arithmetic AST nodes; it never calls `eval()`. A unit test verifies that `2**10` returns `1024` and an import expression is rejected.

## Implementation map

- `assistant.py`: Task 1 stateless baseline.
- `tools.py`: typed tool registry, required-argument lists, safe AST calculator.
- `agent.py`: strict-JSON Reason → Act → Observe loop, dispatch, observations, termination and run snapshots.
- `memory.py`: short-term history support and persistent JSON facts with remember/recall.
- `guards.py`: model retries with exponential backoff, per-tool timeout helper and required-argument validation.
- `scenario.py`: selected Scenario B, support-ticket routing.
- `tests/`: unit tests for tools, agent behaviour and guardrails.
- `traces/`: structured run snapshots and labelled evidence.
- `notes.txt`, `data/tickets.json`: assessment inputs.
- `routing.csv`: generated scenario artefact after approval.

## Task 1 versus Task 3

The Task 1 assistant receives one question and returns one completion. It has no tool registry or action loop, so it cannot inspect `notes.txt` and must acknowledge that limitation rather than calculate from the file. Task 3 receives a goal, requests a structured decision, validates the selected action, invokes a registered tool and appends the observation to its history. It can therefore read the file, calculate from the observed content and return an answer grounded in tool results. The key difference is the action-feedback cycle and explicit termination condition, not simply a longer prompt.

## Robustness evidence (Task 5)

The controls are implemented in the agent/tool path and exercised by tests or captured traces. Representative evidence excerpts:

```text
[STEP LIMIT] Step limit reached without a final answer. (traces/step_limit_evidence.json)
[TIMEOUT] timeout after 0.01s — exercised by tests/test_guards.py
[RETRY] simulated transient failure; retry then success — exercised by tests/test_guards.py
[SCHEMA CHECK] Rejected args: missing required keys ['path'].
[CONFIRMATION] write_file requested. Explicit approval is required; write not performed.
[SECRET HYGIENE] OPENAI_API_KEY is read from the environment; no key is committed.
```

The retry helper permits up to three attempts with exponential backoff. Tool calls use a timeout and required-argument validation before dispatch. File writes require the explicit approval flag and run approval. `traces/guardrail_evidence.txt`, `traces/step_limit_evidence.json`, and `tests/test_guards.py` provide supporting evidence. The model call is wrapped with the retry helper; the OpenAI client has a 20-second request timeout.

## Scenario failure / troubleshooting and fix

During development, the test suite initially attempted to use the live model when an API key was configured. That made agent tests dependent on model output and caused nondeterministic assertions. The fix was to isolate tests from the live API by removing `OPENAI_API_KEY` in the relevant tests and exercising the deterministic offline policy instead. This made the test suite reproducible; the live model path was separately exercised manually. The scenario also validates required tool arguments and asks for approval before writing the CSV, so declining approval safely prevents the write.

## Execution evidence

The committed evidence includes:
- At least three structured JSON run traces in `traces/`.
- Agent run output and a step-limit termination trace.
- Memory transcript showing a fact stored and recalled in a new process.
- Labelled guardrail evidence and test output.
- Scenario trace snapshots and the generated `routing.csv`.

Run `pytest -q` to reproduce the automated checks. The recorded local result was **9 passed**.

## Reflection (approximately 300 words)

This implementation progresses from a stateless completion to a goal-driven agent. The baseline assistant demonstrates the control condition: it receives only a question and has no way to inspect a local file. The tool layer adds small functions with explicit names, descriptions and required arguments. File access is restricted to the project workspace, and arithmetic is evaluated by walking an allowlisted abstract syntax tree rather than executing arbitrary Python.

The agent uses a strict JSON decision format. Each iteration records a thought summary, selected action and arguments, executes the selected tool, and appends the observation to the conversation history. A final action ends the run, while a hard step limit prevents an endless loop. When an API key is configured, the model selects tools. An offline deterministic policy is also provided so the assessment can be executed without credentials; this fallback is identified as a test mode rather than a model response.

Short-term state is represented by the history maintained during a run. Long-term state is stored in `memory.json`, allowing a separate process to recall a fact. Every run writes a JSON snapshot under `traces/`. Robustness controls include model retries with exponential backoff, per-tool timeouts, required-argument validation, unknown-tool rejection and an explicit approval gate for file writes. Secrets are read from environment variables and are not committed.

The selected support-ticket scenario reads a JSON input, classifies tickets into the three requested categories, flags outage-related tickets for escalation and writes a CSV artefact only after confirmation. The scenario classifier uses transparent keyword rules rather than an LLM decision. During testing, live-model-dependent assertions proved nondeterministic; isolating automated tests from the API resolved this and made the suite reproducible. The traces and tests provide evidence, while the README documents setup and execution. In a live deployment, tool permissions, audit retention and classification quality would need further evaluation, but those additions are outside this assessment's requested scope.
