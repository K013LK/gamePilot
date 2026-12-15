"""Verify the two recorded runs offline. No automation or input injection."""
from pathlib import Path
import json
from statistics import median
from Relay import maze,V

data=json.loads(Path(__file__).with_name("Phase0.json").read_text())
for run in data["runs"]:
    n=run["n"]
    grid,goal=maze(run["seed"],n)
    x,y,d=run["initial"]
    assert [x,y,d]==[0,0,grid[0].index(1)]
    assert run["exit"]==[goal%n,goal//n]
    for e in run["events"]:
        assert e["before"]==[x,y,d]
        s=e["source"]
        if s in ("w","a","s","d"):
            h=(d+"wdsa".index(s))%4
            valid=grid[y*n+x][h]
            assert e["result"]==("step" if valid else "blocked")
            if valid:
                x+=V[h][0]
                y+=V[h][1]
        else:
            assert e["result"]=="turn"
            d=(d+{"left":-1,"right":1,"dragRight":1,"clickRight":1}[s])%4
        assert e["after"]==[x,y,d]
    assert y*n+x==goal and run["duration_ms"]==e["at_ms"]
    print(run["protocol"],len(run["events"]),"inputs",run["duration_ms"],"ms")
t=data["timing_run1"]
assert len(t)==len(data["runs"][0]["events"])
print("Median image-to-action gap, ms",median(r[1] for r in t))
print("Median input call, ms",median(r[2] for r in t))
print("Median action-to-image return, ms",median(sum(r[2:]) for r in t))
