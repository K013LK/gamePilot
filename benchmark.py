"""Offline grid simulation. No pixels, desktop input, or hidden-map access by the policy."""
import csv
import sys
from collections import deque
from pathlib import Path
from statistics import mean
from world import maze, V

class Explorer:
    """DFS with a relative origin, fixed compass order and a return stack."""
    def __init__(self):
        self.position = (0, 0)
        self.visited = {self.position}
        self.back = []

    def choose(self, openings):
        # The only observation is four open/closed bits in N,E,S,W order.
        x, y = self.position
        for direction, (dx, dy) in enumerate(V):
            candidate = x + dx, y + dy
            if openings[direction] and candidate not in self.visited:
                self.visited.add(candidate)
                self.position = candidate
                self.back.append((direction + 2) % 4)
                return direction
        if not self.back:
            return None
        direction = self.back.pop()
        dx, dy = V[direction]
        self.position = x + dx, y + dy
        return direction

def shortest(grid, n, goal):
    """Full-map BFS for scoring only, after the trial."""
    queue = deque([(0, 0)])
    seen = {0}
    while queue:
        cell, distance = queue.popleft()
        if cell == goal:
            return distance
        for j, shift in enumerate((-n, 1, n, -1)):
            other = cell + shift
            if grid[cell][j] and other not in seen:
                queue.append((other, distance + 1))
                seen.add(other)
    raise ValueError("Disconnected exit")

def trial(seed, n):
    grid, goal = maze(seed, n)
    agent = Explorer()
    current = steps = 0
    while current != goal and steps < 2 * (n*n - 1):
        choice = agent.choose(tuple(grid[current]))
        if choice is None or not grid[current][choice]:
            break
        current += (-n, 1, n, -1)[choice]
        steps += 1
    best = shortest(grid, n, goal)
    success = current == goal
    return dict(seed=seed, size=n, success=int(success), steps=steps,
                shortest=best, efficiency=round(best / steps, 5) if success else 0)

def evaluate():
    # Keep 274–276 reserved for future screen tests.
    return [trial(seed, n) for n in (3, 5, 8) for seed in range(1001, 1011)]

if __name__ == "__main__":
    rows = evaluate()
    if "--write" in sys.argv:
        with Path(__file__).with_name("simulation.csv").open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    for size in (3, 5, 8, None):
        group = [r for r in rows if size is None or r["size"] == size]
        print(size or "All", sum(r["success"] for r in group), "/", len(group),
              "mean efficiency", round(mean(r["efficiency"] for r in group), 4),
              "steps", sum(r["steps"] for r in group))
