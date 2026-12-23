# Topic 2 — What Makes an AI System Agentic?

Trace-first assessment implementation: five falsifiable agentic properties, a stateful 5×5 gridworld, JSON audit harness, autonomy ladder, and three-system comparison.

## Setup
Python 3.10+.
```powershell
cd topic2
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
python run_assessment.py
```

## Files
- agentic_props.py — five executable predicates with pass/fail evidence.
- gridworld.py — 5×5 world; look() observes, move()/push() mutate; shortest-path agent.
- audit.py — trace scorecard (20 points per property), exit code 0 at >=60, otherwise 1. Supports Topic 1 wrapper traces as well as Topic 2 traces.
- experiment.py — supervised, write-gated, unattended policy comparison; JSON/CSV results.
- comparators.py — plain chatbot and fixed workflow baseline traces.
- run_assessment.py — generates traces, scorecards, and experiment artifacts.
- tests/ — automated tests.
- traces/ and reports/ — generated evidence.

## Falsifiable predicates
1. Goal: same non-empty goal on every step; missing or changing goal fails.
2. Environment: at least one non-empty observation labelled as external environment state; prompt-only evidence fails.
3. Observation feedback: a later decision must reference a prior observation ID or content.
4. Action: a successful world-changing action must appear; reads and failed mutations do not pass.
5. Autonomy: human interventions / decisions must be <= 0.25; empty traces fail.
Each property has negative test cases. Audit score = 20 points per pass.

## Autonomy experiment
This is an offline deterministic simulation. Tokens and estimated API cost are zero because no model API is called. Wall time is measured on the machine running the experiment. Human time assumes two seconds per confirmation; it is an explicit modelling assumption, not a user study. All three settings execute the same route; only the confirmation policy changes. Zero simulated incidents do not establish that unattended production use is safe.

## Comparative results
The gridworld agent observes the map, uses the observation to plan, and changes its position: 100/100. The plain chatbot has a goal but no environment sensing, feedback, or world-changing action and requires human input: 20/100. The fixed workflow performs actions but follows a hard-coded sequence without adapting to prior observations: 80/100. A dependable workflow can outperform a weak agent in production when steps are stable, auditable, and predictable.

## Recommendation (approximately 200 words)
I recommend shipping the **write-gated** setting. It provides a practical balance between useful autonomy and human oversight: the agent can inspect the environment, plan a route, and perform low-risk navigation without asking a person to approve every observation or movement. A human checkpoint remains at the point where the workflow would create a persistent change. In this experiment, supervised mode required nine confirmations and an assumed 18 seconds of human time; write-gated mode required one confirmation and an assumed two seconds; unattended mode required none. All three completed the same route, and the simulation used no model tokens or API spend.

The risk accepted by write-gating is that an agent may still make a poor decision before it reaches a write operation. Therefore, approval alone is not enough. A production implementation should limit the agent to least-privilege tools, validate every write, record the goal and observation history, make operations idempotent where possible, and provide a rollback path. Reviewers should see the proposed change and its evidence before approving it. I would not ship fully unattended writes until representative real-world runs establish reliable outcomes, recovery behaviour, and acceptable incident rates. This recommendation is based on the controlled offline experiment, not a live user trial.

## Bonus: adaptivity
`adaptivity.py` adds a sixth, optional check. It passes only when two consecutive failed observations are followed by a different strategy that references the failures. `tests/test_adaptivity.py` proves both the passing recovery and the failing repeated-action case. This is reported separately and does not change the five-property base score of 100 points.

## Reflection
This assessment turns the abstract idea of an agent into observable evidence. A system is not agentic merely because it uses an LLM or a sophisticated prompt. The audit checks whether a persistent goal appears throughout the trace, whether the system senses external state, whether observations influence later decisions, whether actions change the environment, and how often a human must intervene. Each predicate has a negative case, making the criteria falsifiable.

The gridworld demonstrates the difference between a prompt and an environment. The agent is not given the obstacle layout in its goal. It calls look() to discover boxes, plans around them, and calls move() to change its position. The trace preserves the observation and references it in subsequent decisions. The audit harness scores this trace alongside weaker baselines. A plain chatbot can describe a solution but cannot inspect or change the world. A fixed workflow can execute actions, but follows a prewritten sequence and does not adapt to observations. Actions alone are insufficient evidence of agentic behaviour.

The autonomy ladder makes the human-control trade-off measurable. Supervised operation provides oversight but creates the most interruption. Unattended operation removes friction but increases the consequences of an unchecked mistake. Write-gated operation is the recommended compromise because it permits low-risk steps while retaining a human checkpoint for persistent changes. The experiment is offline and deterministic, so token use and API cost are zero; measured wall time and the stated human-time assumption must be interpreted accordingly.

A limitation is that this small gridworld is simplified, and its metrics do not represent production incidents or real human response times. A next step would connect the same trace schema to the Topic 1 LLM agent, add richer failure recovery, and evaluate write-gating using real task logs. Agentic behaviour should be judged from trace evidence, not labels.
