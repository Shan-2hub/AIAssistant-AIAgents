import time
from guards import call_with_timeout, with_retry, validate_args

def test_timeout():
    result = call_with_timeout(lambda: time.sleep(0.1), {}, seconds=0.01)
    assert result.startswith("timeout")

def test_retry_then_success():
    state = {"n": 0}
    @with_retry(attempts=3, base=0)
    def flaky():
        state["n"] += 1
        if state["n"] < 2:
            raise RuntimeError("transient")
        return "ok"
    assert flaky() == "ok"
    assert state["n"] == 2

def test_schema_rejects_missing():
    assert validate_args({"args": ["path"]}, {}) == ["path"]
