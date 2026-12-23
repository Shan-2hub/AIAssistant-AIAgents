"""Task 5: retries, per-tool timeout, and shared guardrail helpers."""
import functools
import queue
import threading
import time
from typing import Callable

def with_retry(attempts: int = 3, base: float = 0.2):
    def deco(fn: Callable):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for i in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:
                    if i == attempts - 1:
                        raise
                    print(f"[retry {i + 1}/{attempts}] {type(exc).__name__}: {exc}")
                    time.sleep(base * (2 ** i))
        return wrapper
    return deco

def call_with_timeout(fn: Callable, kwargs: dict, seconds: float = 5.0) -> str:
    """Run in a daemon thread so a timed-out function cannot hold up process exit."""
    result = queue.Queue(maxsize=1)
    def target():
        try:
            result.put((True, fn(**kwargs)))
        except BaseException as exc:
            result.put((False, exc))
    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(seconds)
    if thread.is_alive():
        print(f"[timeout] tool exceeded {seconds}s")
        return f"timeout after {seconds}s"
    ok, value = result.get()
    if ok:
        return str(value)
    raise value

def validate_args(tool: dict, args: dict) -> list[str]:
    if not isinstance(args, dict):
        return ["arguments must be a JSON object"]
    return [name for name in tool["args"] if name not in args]
