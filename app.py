"""Small web interface for the Topic 1 AI Agent assessment."""
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from agent import run as run_agent

app = FastAPI(title="AI Assistants to AI Agents", version="1.0.0")

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Agent Demo</title>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#0b1020;color:#e8ecf8;font:16px system-ui,sans-serif}
main{max-width:900px;margin:48px auto;padding:24px}.panel{background:#151d33;border:1px solid #2b3858;border-radius:16px;padding:24px}
h1{margin:0 0 8px;font-size:clamp(28px,5vw,42px)}p{color:#b7c3df;line-height:1.6}
textarea{width:100%;min-height:120px;padding:14px;border-radius:10px;border:1px solid #405074;background:#0d1426;color:#fff;font:inherit}
button{margin-top:14px;padding:12px 20px;border:0;border-radius:10px;background:#7c9cff;color:#071126;font-weight:700;cursor:pointer}
button:disabled{opacity:.5;cursor:wait}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#080d19;padding:16px;border-radius:10px;max-height:480px;overflow:auto}
.small{font-size:13px}.status{color:#9fb6ff}
</style></head><body><main><section class="panel">
<h1>From AI Assistants to AI Agents</h1>
<p>Try the assessment agent. It follows a Reason → Act → Observe loop, uses registered tools, and records a trace for each run.</p>
<p class="small status">Runtime mode: <b id="mode">checking…</b></p>
<label for="goal"><b>Give the agent a goal</b></label>
<textarea id="goal">Read notes.txt, sum every number in it, and report the total.</textarea>
<br><button id="run">Run agent</button>
<p id="status" class="small" aria-live="polite"></p>
<h2>Agent result</h2><pre id="result">Your result and execution trace will appear here.</pre>
<p class="small">Demo safety: file access is restricted to the project workspace. File-writing approval is not exposed through this public demo.</p>
</section></main><script>
const $=id=>document.getElementById(id);
fetch('/health').then(r=>r.json()).then(d=>$('mode').textContent=d.model_enabled?'Live model enabled':'Offline deterministic demo').catch(()=>$('mode').textContent='Unavailable');
$('run').addEventListener('click',async()=>{const goal=$('goal').value.trim();if(!goal){$('status').textContent='Enter a goal first.';return}
$('run').disabled=true;$('status').textContent='Agent is working…';$('result').textContent='';
try{const r=await fetch('/api/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({goal})});const d=await r.json();if(!r.ok)throw new Error(d.detail||'Request failed');$('result').textContent=JSON.stringify(d,null,2);$('status').textContent='Completed. Run ID: '+d.run_id}
catch(e){$('status').textContent='Error: '+e.message}finally{$('run').disabled=false}});
</script></body></html>"""

class RunRequest(BaseModel):
    goal: str = Field(min_length=3, max_length=1000)
    max_steps: int = Field(default=8, ge=1, le=8)

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE

@app.get("/health")
def health():
    return {"status": "ok", "model_enabled": bool(os.getenv("OPENAI_API_KEY"))}

@app.post("/api/run")
def execute_agent(payload: RunRequest):
    try:
        return run_agent(payload.goal, max_steps=payload.max_steps, approval=False)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent run failed: {type(exc).__name__}: {exc}")
