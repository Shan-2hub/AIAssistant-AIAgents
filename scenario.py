"""Task 6, Scenario B: agentic support-ticket routing workflow."""
import csv
import io
import json
import uuid
from tools import TOOLS
from guards import call_with_timeout, validate_args
from memory import snapshot

def run_scenario() -> dict:
    trace = []
    # Reason: inspect the ticket batch before selecting classification actions.
    read_tool = TOOLS["read_file"]
    raw = call_with_timeout(read_tool["fn"], {"path": "data/tickets.json"}, seconds=5)
    trace.append({"step": 1, "thought": "Inspect the supplied ticket batch.", "action": "read_file",
                  "args": {"path": "data/tickets.json"}, "observation": "ticket JSON loaded"})
    tickets = json.loads(raw)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ticket_id", "category", "escalated", "ticket_text"])
    step = 2
    for ticket in tickets:
        tool = TOOLS["classify_ticket"]
        args = {"text": ticket["text"]}
        missing = validate_args(tool, args)
        if missing:
            raise ValueError(f"Rejected classifier args: {missing}")
        category = call_with_timeout(tool["fn"], args, seconds=5)
        escalated = "yes" if "outage" in ticket["text"].lower() else "no"
        writer.writerow([ticket["id"], category, escalated, ticket["text"]])
        trace.append({"step": step, "thought": f"Classify ticket {ticket['id']} and check outage escalation.",
                      "action": "classify_ticket", "args": {"text": ticket["text"]},
                      "observation": {"ticket_id": ticket["id"], "category": category, "escalated": escalated}})
        step += 1

    content = output.getvalue()
    print("CONFIRMATION: The agent will create routing.csv. Approve? [y/N]")
    approved = input().strip().lower() == "y"
    write_tool = TOOLS["write_file"]
    args = {"path": "routing.csv", "content": content, "approved": approved}
    if not approved:
        observation = "confirmation required: user approval not supplied; no file written"
    else:
        observation = call_with_timeout(write_tool["fn"], args, seconds=5)
    trace.append({"step": step, "thought": "Write the routing artefact only after explicit approval.",
                  "action": "write_file", "args": {"path": "routing.csv", "approved": approved},
                  "observation": observation})
    trace.append({"step": step + 1, "thought": "Evaluate whether the requested scenario is complete.",
                  "action": "final", "args": {}, "observation": "scenario completed" if approved else "scenario stopped safely"})
    run_id = uuid.uuid4().hex[:12]
    snapshot(f"scenario_{run_id}", {"scenario": "support-ticket-router", "trace": trace})
    return {"run_id": run_id, "status": observation, "trace": trace}

if __name__ == "__main__":
    print(json.dumps(run_scenario(), indent=2))
