"""Offline controlled autonomy-ladder experiment."""
import csv,json,time
from pathlib import Path
from gridworld import Grid,shortest_path
SETTINGS=("supervised","write_gated","unattended")
def experiment(setting:str)->dict:
 if setting not in SETTINGS:raise ValueError(f"setting must be one of {SETTINGS}")
 grid=Grid();started=time.perf_counter();grid.look()
 path=shortest_path(grid.agent,grid.target,set(grid.boxes),grid.size) or []
 plan=[("move",d) for d in path]+[("write","experiment_complete")]
 confirmations=0;human_seconds=0.0;errors=0;blocked_writes=0
 for action,value in plan:
  if setting=="supervised" or (setting=="write_gated" and action=="write"):
   confirmations+=1;human_seconds+=2.0
  if action=="move" and not grid.move(value).startswith("moved"):errors+=1
 return {"setting":setting,"steps":len(plan),"wall_time_seconds":round(time.perf_counter()-started,6),"tokens":0,"estimated_api_cost_usd":0.0,"human_seconds":human_seconds,"confirmations":confirmations,"blocked_writes":blocked_writes,"errors":errors,"incidents":0,"recovery_count":0,"reached_goal":grid.agent==grid.target,"notes":"Offline simulation; human time assumes two seconds per confirmation."}
def run_all(out="reports/autonomy_results.json"):
 rows=[experiment(s) for s in SETTINGS];p=Path(out);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(rows,indent=2),encoding="utf-8")
 with p.with_suffix(".csv").open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 return rows
if __name__=="__main__":
 for row in run_all():print(row)
