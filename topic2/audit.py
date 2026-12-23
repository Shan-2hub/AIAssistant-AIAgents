"""Audit Topic 2 traces and legacy Topic 1 traces; non-zero exit below threshold."""
import json,sys
from pathlib import Path
from agentic_props import CHECKS
def audit(path:str)->int:
    data=json.loads(Path(path).read_text(encoding="utf-8"));trace=data.get("trace",data) if isinstance(data,dict) else data
    if not isinstance(trace,list):raise ValueError("trace JSON must be a list or contain a trace list")
    inherited=(data.get("goal") or data.get("scenario") or "Topic 1 recorded agent run") if isinstance(data,dict) else None
    normalized=[]
    for item in trace:
        row=dict(item)
        if inherited and not row.get("goal"):row["goal"]=inherited
        if row.get("action") not in (None,"final","termination","error") and row.get("observation") not in (None,""):row.setdefault("observation_source","environment")
        if row.get("action")=="write_file" and row.get("args",{}).get("approved") is True:row.setdefault("human_input",True)
        else:row.setdefault("human_input",False)
        normalized.append(row)
    score=0;print(f"AUDIT {path}")
    for check in CHECKS:
        r=check(normalized);score+=20 if r.passed else 0
        print(f" {r.name:<14} {'PASS' if r.passed else 'FAIL':<5} {r.reason}")
    print(f" AGENTIC SCORE  {score}/100");return score
if __name__=="__main__":
    if len(sys.argv)<2:raise SystemExit("Usage: python audit.py <trace.json> [minimum_score]")
    threshold=int(sys.argv[2]) if len(sys.argv)>2 else 60
    raise SystemExit(0 if audit(sys.argv[1])>=threshold else 1)
