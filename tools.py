"""Task 2: registered tools with schemas; calculator never uses eval()."""
import ast
import operator
from pathlib import Path
from typing import Any
from memory import remember, recall

WORKSPACE = Path.cwd().resolve()
_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg,
    ast.UAdd: operator.pos, ast.Mod: operator.mod, ast.FloorDiv: operator.floordiv,
}

def _safe_path(path: str) -> Path:
    p = (WORKSPACE / path).resolve()
    if p != WORKSPACE and WORKSPACE not in p.parents:
        raise ValueError("path outside workspace denied")
    return p

def _eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("unsupported or unsafe arithmetic expression")

def calculator(expression: str) -> str:
    if len(expression) > 200:
        raise ValueError("expression too long")
    return str(_eval(ast.parse(expression, mode="eval").body))

def read_file(path: str) -> str:
    p = _safe_path(path)
    return p.read_text(encoding="utf-8")[:12000]

def word_count(text: str) -> str:
    return str(len(text.split()))

def write_file(path: str, content: str, approved: bool = False) -> str:
    if not approved:
        return "confirmation required: write was not performed"
    p = _safe_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"wrote {path}"

def remember_tool(key: str, value: str) -> str:
    return remember(key, value)

def recall_tool(key: str) -> str:
    return recall(key)

def classify_ticket(text: str) -> str:
    """Classify a ticket as billing, bug, or how-to using transparent rules."""
    t = text.lower()
    if any(w in t for w in ("outage", "down", "unavailable", "cannot log in", "can't log in")):
        return "bug"
    if any(w in t for w in ("charged", "charge", "invoice", "billing", "subscription", "payment", "refund")):
        return "billing"
    if any(w in t for w in ("how", "where", "explain", "change", "reset", "configure")):
        return "how-to"
    if any(w in t for w in ("error", "crash", "bug", "fail", "500")):
        return "bug"
    return "how-to"

TOOLS: dict[str, dict[str, Any]] = {
    "read_file": {"fn": read_file, "args": ["path"], "desc": "Read a UTF-8 text file inside the workspace."},
    "word_count": {"fn": word_count, "args": ["text"], "desc": "Count whitespace-separated words."},
    "calculator": {"fn": calculator, "args": ["expression"], "desc": "Evaluate arithmetic safely using an AST allowlist."},
    "remember": {"fn": remember_tool, "args": ["key", "value"], "desc": "Persist a durable fact in memory.json."},
    "recall": {"fn": recall_tool, "args": ["key"], "desc": "Retrieve a durable fact from memory.json."},
    "write_file": {"fn": write_file, "args": ["path", "content", "approved"], "desc": "Write a workspace file only after explicit approval; approved must be true."},
    "classify_ticket": {"fn": classify_ticket, "args": ["text"], "desc": "Classify one support ticket as billing, bug, or how-to."},
}

def describe_tools() -> str:
    return "\n".join(f"- {name}({', '.join(tool['args'])}): {tool['desc']}" for name, tool in TOOLS.items())
