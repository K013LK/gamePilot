# GamePilot · Relay 01

Phase 0 explores screenshot-guided control in an original offline first-person grid maze. Python renders perspective corridors in Tkinter. The controller used in these runs was ChatGPT Computer Use. This package contains the environment, recorded observations and an offline verifier. A standalone Python vision agent remains future work.

## Play a human baseline

Run `python Relay.py` with Python 3.9+ and Tkinter in a writable folder. Use seed 273, size 3 and Human. Press Start / Reset when ready. The clock starts immediately. Tap W/S to move forward or backward, A/D to strafe, and Left/Right or horizontal drag over 30 logical pixels to turn 90 degrees. Avoid holding keys because native autorepeat may move multiple cells. Mint arrows indicate left, forward and right openings. Enter EXIT. A timestamped JSON appears next to the script. Reset ends an unfinished attempt.

For a convenient secondary version, open GamePilot.html locally. Choose Human and the same settings. Export JSON after completion. History uses browser storage when available. The export includes prior local attempts. Browser controls were not exercised in this session. Prefer Python for comparable timing.

## Protocol and evidence

The first run used one input per screenshot. Only the game image, including direction hints, informed navigation. The accessibility refresh provided no maze data. The experimenter intentionally tried a blocked left strafe, then moved forward. One stale screenshot error during setup was resolved by recapturing the window. The second run reused the observed path, kept the initial heading and sent seven keys in a batch. It did not decide from each frame. No game log was consulted until both attempts ended.

| Trial | Inputs | Steps | Turns | Blocked | Game clock |
|---|---:|---:|---:|---:|---:|
| Screen guided | 13 | 7 | 5 | 1 planned | 76.656 s |
| Known route | 7 | 7 | 0 | 0 | 7.031 s |

Run `python verify.py` to replay the logged state transitions without opening a game window. Phase0.json contains both game logs with protocol labels and manually transcribed Computer Use timings in event order. Coordinates are zero-based, x east, y south, headings 0 through 3 are N E S W. The game uses a monotonic timer. draw_submit_ms ends after drawing commands are issued, before file persistence. External timings use Date.now() in milliseconds. Start clicks are excluded.

For 13 first-run events the median input call took 84 ms. Including accessibility refresh and screenshot return gave 329 ms. The median gap between the previous screenshot return and dispatch was 5402 ms, including orchestration and reasoning. Display latency and isolated inference latency remain unmeasured. Recovery took 4026 ms between game events. The second run included 6669 ms before the first key. Its faster finish cannot establish a speedup in autonomous navigation.

Both generators matched for seeds 273 through 280 across sizes 3, 5 and 8. All 24 layouts were connected. Only one layout was played. Independent recognition accuracy remains unmeasured. The later human pilot is in Relay-Baseline-273.csv. Next experiment: test unseen seeds with and without visible path hints, logging predicted openings before each action and scoring against the map only after each run.
