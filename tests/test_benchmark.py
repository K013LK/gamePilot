from pathlib import Path
import csv
import unittest
from benchmark import Explorer, evaluate, shortest
from world import maze

class Tests(unittest.TestCase):
    def test_replay(self):
        rows = evaluate()
        with (Path(__file__).resolve().parents[1]/"simulation.csv").open() as f:
            expected = list(csv.DictReader(f))
        self.assertEqual([{k:str(v) for k,v in r.items()} for r in rows], expected)
        for r in rows:
            self.assertEqual(r["success"], 1)
            self.assertLessEqual(r["shortest"], r["steps"])
            self.assertLessEqual(r["steps"], 2*(r["size"]**2-1))

    def test_dead_end(self):
        agent = Explorer()
        self.assertEqual(agent.choose([0,1,0,0]), 1)
        self.assertEqual(agent.choose([0,0,0,1]), 3)
        self.assertIsNone(agent.choose([0,1,0,0]))

    def test_topology(self):
        for n in (3,5,8):
            for seed in range(1001,1011):
                grid, goal = maze(seed,n)
                self.assertEqual(sum(map(sum,grid)), 2*(n*n-1))
                for i, row in enumerate(grid):
                    for j, connected in enumerate(row):
                        if connected:
                            b=i+(-n,1,n,-1)[j]
                            self.assertTrue(0<=b<n*n)
                            self.assertEqual(abs(i%n-b%n)+abs(i//n-b//n),1)
                            self.assertTrue(grid[b][(j+2)%4])
                self.assertGreater(shortest(grid,n,goal),0)
                for i in range(n*n):
                    self.assertLess(shortest(grid,n,i),n*n)
