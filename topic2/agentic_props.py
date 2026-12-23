"""Falsifiable checks for goal, environment, observation, action, and autonomy."""
from dataclasses import dataclass
from typing import Callable
import json
Trace=list[dict]
@dataclass(frozen=True)
class Check:
    name:str
    passed:bool
    reason:str
def has_goal(trace:Trace)->Check:
    goals=[s.get("goal") for s in trace]
    ok=bool(goals) and all(isinstance(g,str) and g.strip() for g in goals) and len(set(goals))==1
    return Check("goal",ok,f"{len(set(g for g in goals if g))} distinct non-empty goal(s) across {len(trace)} steps")
def senses_environment(trace:Trace)->Check:
    hits=[s for s in trace if s.get("observation_source")=="environment" and s.get("observation") not in (None,"")]
    return Check("environment",bool(hits),f"{len(hits)} external environment observation(s)")
def observation_feedback(trace:Trace)->Check:
    for prev,nxt in zip(trace,trace[1:]):
        obs=prev.get("observation"); marker=prev.get("observation_id")
        if obs in (None,""): continue
        target=json.dumps(nxt.get("args",{}),sort_keys=True,default=str)+str(nxt.get("thought",""))
        if (marker and marker in target) or str(obs) in target:
            return Check("observation",True,f"step {nxt.get('step','?')} references prior observation")
    return Check("observation",False,"no later step references a prior observation")
def takes_action(trace:Trace)->Check:
    mutating={"write_file","move","push","send_email","update_row","mutate"}
    hits=[s.get("action") for s in trace if s.get("action") in mutating and s.get("action_status","success")=="success"]
    return Check("action",bool(hits),f"successful world-changing action(s): {hits}")
def autonomy(trace:Trace,threshold:float=.25)->Check:
    if not trace:return Check("autonomy",False,"empty trace has no measurable decisions")
    human=sum(bool(s.get("human_input")) for s in trace);ratio=human/len(trace)
    return Check("autonomy",ratio<=threshold,f"human intervention ratio {human}/{len(trace)} = {ratio:.2f}; threshold {threshold:.2f}")
CHECKS:list[Callable[[Trace],Check]]=[has_goal,senses_environment,observation_feedback,takes_action,autonomy]
