from gridworld import Grid,run_grid_agent
def test_look_does_not_mutate():
 g=Grid();before=g.agent;assert "B" in g.look() and g.agent==before and g.steps==0
def test_move_wall_and_box():
 g=Grid();assert g.move("up")=="blocked: wall";g.agent=(1,2);assert g.move("right")=="blocked: box"
def test_push_mutates_box():
 g=Grid(agent=(1,2),boxes={(2,2)},target=(4,4));assert g.push("right").startswith("pushed box");assert (3,2) in g.boxes
def test_agent_reaches_goal_under_15():
 r=run_grid_agent();assert r["reached"] and r["steps"]<15 and "B" in r["trace"][0]["observation"]
