import json
from audit import audit
from experiment import experiment
def test_gridworld_audit(tmp_path):
 from gridworld import run_grid_agent
 p=tmp_path/"trace.json";p.write_text(json.dumps(run_grid_agent()));assert audit(str(p))==100
def test_chatbot_audit(tmp_path):
 p=tmp_path/"trace.json";p.write_text(json.dumps([{"step":1,"goal":"x","action":"final","args":{},"observation":"ok","observation_source":"prompt","human_input":True}]));assert audit(str(p))==20
def test_autonomy_ladder():
 rows=[experiment(s) for s in ("supervised","write_gated","unattended")]
 assert all(r["reached_goal"] for r in rows) and rows[0]["confirmations"]>rows[1]["confirmations"]>rows[2]["confirmations"]
def test_topic1_legacy_schema(tmp_path):
 legacy={"scenario":"topic1","trace":[{"step":1,"action":"read_file","args":{"path":"a"},"observation":"loaded"},{"step":2,"action":"write_file","args":{"approved":True},"observation":"written"},{"step":3,"action":"final","args":{},"observation":"done"}]}
 p=tmp_path/"old.json";p.write_text(json.dumps(legacy));assert audit(str(p))>=40
