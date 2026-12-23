"""Baseline traces for a plain chatbot and a fixed workflow."""
import json
from pathlib import Path
def chatbot_trace():
 return [{"step":1,"goal":"Reach the target tile in the gridworld","thought":"Answer from prompt only; no environment access.","action":"final","args":{},"observation":"I would move toward the target.","observation_source":"prompt","human_input":True,"action_status":"none"}]
def workflow_trace():
 goal="Reach the target tile in the gridworld"
 return [
 {"step":1,"goal":goal,"thought":"Run first hard-coded instruction.","action":"move","args":{"direction":"right"},"observation":"moved right to (1, 0)","observation_source":"environment","observation_id":"wf-1","human_input":False,"action_status":"success"},
 {"step":2,"goal":goal,"thought":"Run next hard-coded instruction; ignores previous result.","action":"move","args":{"direction":"right"},"observation":"moved right to (2, 0)","observation_source":"environment","observation_id":"wf-2","human_input":False,"action_status":"success"},
 {"step":3,"goal":goal,"thought":"Run final hard-coded instruction.","action":"move","args":{"direction":"down"},"observation":"moved down to (2, 1)","observation_source":"environment","observation_id":"wf-3","human_input":False,"action_status":"success"}]
def write_baselines(folder="traces"):
 p=Path(folder);p.mkdir(exist_ok=True)
 for name,trace in [("plain_chatbot",chatbot_trace()),("fixed_workflow",workflow_trace())]:
  (p/f"{name}.json").write_text(json.dumps(trace,indent=2),encoding="utf-8")
