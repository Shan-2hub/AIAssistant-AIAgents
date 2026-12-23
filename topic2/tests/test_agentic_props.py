from agentic_props import has_goal,senses_environment,observation_feedback,takes_action,autonomy
GOOD=[{"step":1,"goal":"reach","action":"look","args":{},"observation":"box","observation_source":"environment","observation_id":"obs-1","human_input":False},{"step":2,"goal":"reach","thought":"use obs-1","action":"move","args":{"based_on":"obs-1"},"observation":"moved","observation_source":"environment","human_input":False,"action_status":"success"}]
BAD=[{"step":1,"goal":"x","action":"final","args":{},"observation":"done","observation_source":"prompt","human_input":True}]
def test_all_properties_pass():assert all(c.passed for c in [has_goal(GOOD),senses_environment(GOOD),observation_feedback(GOOD),takes_action(GOOD),autonomy(GOOD)])
def test_all_properties_fail_without_evidence():
 assert not has_goal([]).passed;assert not senses_environment(BAD).passed;assert not observation_feedback(BAD).passed;assert not takes_action(BAD).passed;assert not autonomy(BAD).passed
def test_goal_is_persistent():assert not has_goal([{"goal":"a"},{"goal":"b"}]).passed
def test_autonomy_threshold():assert autonomy(GOOD,.25).passed and not autonomy(BAD,0).passed
