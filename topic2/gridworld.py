"""5x5 gridworld; layout is learned through look(), state changes via move()/push()."""
from dataclasses import dataclass,field
@dataclass
class Grid:
    size:int=5
    agent:tuple[int,int]=(0,0)
    boxes:set[tuple[int,int]]=field(default_factory=lambda:{(2,2),(3,1)})
    target:tuple[int,int]=(4,4)
    steps:int=0
    def look(self)->str:
        rows=[]
        for y in range(self.size):
            row=""
            for x in range(self.size):
                c=(x,y);row+="A" if c==self.agent else "B" if c in self.boxes else "T" if c==self.target else "."
            rows.append(row)
        return "\n".join(rows)
    def move(self,direction:str)->str:
        delta={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}
        if direction not in delta:return f"invalid direction {direction}"
        dx,dy=delta[direction];x,y=self.agent[0]+dx,self.agent[1]+dy
        if not(0<=x<self.size and 0<=y<self.size):return "blocked: wall"
        if (x,y) in self.boxes:return "blocked: box"
        self.agent=(x,y);self.steps+=1
        return f"moved {direction} to {self.agent}"+(" | GOAL REACHED" if self.agent==self.target else "")
    def push(self,direction:str)->str:
        delta={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}
        if direction not in delta:return f"invalid direction {direction}"
        dx,dy=delta[direction];x,y=self.agent;box=(x+dx,y+dy);dest=(x+2*dx,y+2*dy)
        if box not in self.boxes:return "blocked: no box in that direction"
        if not(0<=dest[0]<self.size and 0<=dest[1]<self.size) or dest in self.boxes or dest==self.target:return "blocked: box destination unavailable"
        self.boxes.remove(box);self.boxes.add(dest);self.agent=box;self.steps+=1
        return f"pushed box {box} to {dest}; agent at {self.agent}"
def shortest_path(start,target,blocked,size):
    from collections import deque
    q=deque([(start,[])]);seen={start};moves={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}
    while q:
        pos,path=q.popleft()
        if pos==target:return path
        for name,(dx,dy) in moves.items():
            nxt=(pos[0]+dx,pos[1]+dy)
            if 0<=nxt[0]<size and 0<=nxt[1]<size and nxt not in blocked and nxt not in seen:
                seen.add(nxt);q.append((nxt,path+[name]))
    return None
def run_grid_agent(grid=None):
    grid=grid or Grid();goal="Reach the target tile in the gridworld";layout=grid.look()
    trace=[{"step":1,"goal":goal,"thought":"Inspect environment before planning.","action":"look","args":{},"observation":layout,"observation_source":"environment","observation_id":"obs-1","human_input":False,"action_status":"success"}]
    blocked={(x,y) for y,row in enumerate(layout.splitlines()) for x,ch in enumerate(row) if ch=="B"}
    path=shortest_path(grid.agent,grid.target,blocked,grid.size)
    for i,d in enumerate(path or [],start=2):
        prev=trace[-1];result=grid.move(d)
        trace.append({"step":i,"goal":goal,"thought":f"Prior observation {prev['observation_id']} informs next move.","action":"move","args":{"direction":d,"based_on":prev["observation_id"]},"observation":result,"observation_source":"environment","observation_id":f"obs-{i}","human_input":False,"action_status":"success" if result.startswith("moved") else "blocked"})
    return {"goal":goal,"reached":grid.agent==grid.target,"steps":grid.steps,"grid":grid.look(),"trace":trace}
