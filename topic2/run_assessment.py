"""Generate Topic 2 traces, scorecards, and autonomy metrics."""
import json
from pathlib import Path
from gridworld import run_grid_agent
from comparators import write_baselines
from experiment import run_all
from audit import audit
def main():
 t=Path("traces");t.mkdir(exist_ok=True);result=run_grid_agent()
 assert result["reached"] and result["steps"]<15
 (t/"gridworld_agent.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
 write_baselines(t);run_all()
 for name in ("gridworld_agent","plain_chatbot","fixed_workflow"):
  score=audit(str(t/f"{name}.json"));Path("reports",f"{name}_score.txt").write_text(f"{name}: {score}/100\n",encoding="utf-8")
 print(f"Gridworld reached target in {result['steps']} moves.")
if __name__=="__main__":main()
