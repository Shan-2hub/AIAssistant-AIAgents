from adaptivity import check_adaptivity
def test_strategy_changes_after_two_failures():
 trace=[{"action":"move","action_status":"blocked","observation":"blocked: wall","observation_id":"f1"},{"action":"move","action_status":"blocked","observation":"blocked: wall","observation_id":"f2"},{"action":"look","thought":"reassess after f1 and f2","args":{},"action_status":"success"}]
 assert check_adaptivity(trace).passed
def test_no_adaptation_when_agent_repeats_failed_action():
 trace=[{"action":"move","action_status":"error","observation_id":"f1"},{"action":"move","action_status":"error","observation_id":"f2"},{"action":"move","thought":"retry same move","args":{},"action_status":"error"}]
 assert not check_adaptivity(trace).passed
