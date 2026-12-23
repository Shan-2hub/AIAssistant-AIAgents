import json
from agent import run

def test_agent_uses_multiple_tools_and_finishes(monkeypatch):
    # Keep unit tests deterministic even when the developer has a live .env key.
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    result = run("Read notes.txt, sum every number in it, report the total.")
    assert "2095" in result["answer"]
    actions = [x["action"] for x in result["trace"]]
    assert "read_file" in actions
    assert "calculator" in actions
    assert actions[-1] == "final"

def test_step_limit(monkeypatch):
    # Test the hard stop independently of live model behavior.
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    result = run("This is an unsolvable goal.", max_steps=2)
    assert len(result["trace"]) >= 2
    assert "Step limit" in result["answer"]
