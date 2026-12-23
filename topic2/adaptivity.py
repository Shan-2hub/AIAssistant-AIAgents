"""Bonus property: strategy changes after two consecutive failed observations."""
from dataclasses import dataclass
@dataclass(frozen=True)
class AdaptivityCheck:
    name:str
    passed:bool
    reason:str
def check_adaptivity(trace:list[dict])->AdaptivityCheck:
    for i in range(len(trace)-2):
        first,second,next_step=trace[i:i+3]
        failed=lambda s: s.get("action_status") in {"error","blocked","failed"} or str(s.get("observation","")).lower().startswith(("error","blocked","failed"))
        if failed(first) and failed(second):
            previous_actions={first.get("action"),second.get("action")}
            next_action=next_step.get("action")
            refs=str(next_step.get("thought",""))+str(next_step.get("args",{}))
            if next_action not in previous_actions and all(str(s.get("observation_id","")) in refs for s in (first,second) if s.get("observation_id")):
                return AdaptivityCheck("adaptivity",True,f"strategy changed to {next_action!r} after two consecutive failures")
            return AdaptivityCheck("adaptivity",False,"two failures occurred, but the next step did not demonstrate a referenced strategy change")
    return AdaptivityCheck("adaptivity",False,"no two consecutive failed observations followed by a strategy change")
