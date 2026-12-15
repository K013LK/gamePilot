# GamePilot · Relay

An offline navigation benchmark with three distinct experiments. Relay 02 is a continuous first-person maze. A Python baseline explores the same grid topology using perfect local observations. The archived Phase 0 test used screenshot-guided Computer Use in a different, turn-based interface.

## Run it

- **Play** · Open Relay02.html locally in a desktop browser with WebGL. No CDN, server or install is required. The interface is in Chinese. Choose 教程 for practice, then 正式测试 for a timed trial. Hold WASD, aim with the mouse or drag horizontally, and use arrow keys if mouse capture is unavailable. P pauses, M toggles the map. Reach the center of the green exit cell. Export with 导出 JSON.
- **Benchmark** · From this directory run the commands below with Python 3.10+ and Node 18+. No third-party modules are needed. Phase 0 verification imports Tkinter, which some Python distributions omit.

```sh
python benchmark.py
python -m unittest discover -s tests -v
node tests/check.cjs
node tests/flow.cjs
python phase0/verify.py
```

Use `python benchmark.py --write` only when regenerating simulation.csv. The regression tests compare against the checked-in file. Keep individual exports private unless reviewed for timestamps and participant information.

## Findings

| Experiment | Input | Outcome |
| --- | --- | --- |
| Phase 0 screenshot navigation | Visible hints, keyboard, click and drag | One 3×3 maze completed in 76.656 s, including an intentional collision |
| Phase 0 replay | Previously observed route, batched keys | Same maze completed in 7.031 s |
| Human usability pilot | Five browser attempts on the same 3×3 maze | One reset, four completions. Best time 9.380 s |
| Python simulation | Four local wall bits and perfect movement | 30 of 30 deterministic cases reached the goal |

The first human attempt was labeled familiarization after the participant reported difficulty interpreting movement and geometry. The web and native controls, prior knowledge and collision protocol differ. The pilot cannot rank human and agent performance. See phase0/Relay-Baseline-273.csv and phase0/Phase0.json.

## How the simulation works

world.py generates a connected spanning tree via randomized depth-first search. Explorer in benchmark.py receives only the immediate openings in north, east, south, west order. It keeps relative coordinates, a visited set and a return stack. The simulator checks for arrival and runs a separate breadth-first search after the attempt to score the path. Each tree edge can be traversed at most twice. Success is expected under these assumptions. Efficiency exposes unnecessary backtracking.

| Size | Cases | Total steps | Mean efficiency |
| --- | ---: | ---: | ---: |
| 3×3 | 10 | 78 | 96.0% |
| 5×5 | 10 | 227 | 90.9% |
| 8×8 | 10 | 682 | 69.4% |
| All | 30 | 987 | 85.4% |

Seeds 1001 through 1010 were reused per size. Efficiency is the shortest distance divided by executed steps, averaged over cases. A failed trial scores zero. These are deterministic grid simulations. No screen recognition, live keystrokes, execution speed or model training is involved.

## Relay 02 · validation and next trial

The WebGL version adds continuous collision-aware motion, numbered wall panels, a tutorial and an optional map. Every run retains its mode, assistance flag, timestamped actions, collision episodes and sampled [elapsed_ms, x, z, yaw_rad, pitch_rad] trajectory. Angles are in radians with yaw zero facing north. Pauses stop the clock. Opening the map at any time marks a run assisted. A trial times out at five active minutes. Export before closing. Browser storage on local files varies.

Automated checks covered 3,920 directed movements and a simulated UI lifecycle. The browser and Python generators were compared for the 30 simulation cases. A human browser pilot completed the tutorial in 8.602 s, then reached the exit on a 5×5 maze (seed 274) in 18.726 s of active time with the map disabled. The export recorded 33 movement key presses, eight wall-contact episodes and one pause. One trial establishes feasibility only. Pointer lock and rendering quality were not independently measured.

For the next human pilot use one attempt each on 5×5 seeds 275 and 276 with the map disabled. Log resets and timeouts. Compare only within the same interface and assistance condition. A future vision adapter must infer navigation from pixels and report per-direction accuracy and errors on unseen layouts separately from this baseline.

## Attribution

Developed with ChatGPT Codex assistance. The participant performed the human pilot and reported usability issues. Computer Use controlled the native Phase 0 agent runs. The Python simulation is a separate algorithmic reference.
