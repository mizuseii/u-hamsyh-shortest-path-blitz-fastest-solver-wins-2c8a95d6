[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/mizuseii/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/mizuseii/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz — Fastest Solver

Entry for the [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) bounty on [make.fun](https://make.fun/?ref=nzf9nzj2).

`main.py` (Python 3.13, stdlib only, no network) answers exact single-source
shortest-path queries on large sparse directed graphs with non-negative
integer weights. It reads one case from `/input/<id>.in` and writes one
answer per query to `/output/<id>.out`.

## Algorithm

- **One Dijkstra per distinct query source**, queries grouped by source —
  never one search per query.
- **Early stop**: a source's search ends as soon as all of that source's
  targets are settled (popped from the heap with their final distance).
- **CSR adjacency** (two flat arrays) for a tight relaxation loop.
- **Version-stamped distance array**: a single `dist` list plus a stamp
  array, so per-source setup is O(reach), not O(N) — critical for the
  many-sources test (291 sources).
- **Exact integers throughout** — no floats anywhere, so answers past
  2^53 (up to ~10^16) stay exact.
- Fast byte-split parsing (`data.split()` + `map(int, ...)`) and a single
  joined-string write. M = 0 is answered without any Dijkstra.

## Benchmarks (this VM, Python 3.12, wall incl. interpreter startup)

| Test | Result |
| --- | --- |
| Practice test p1 (13,003 nodes, 27,207 edges, 10,000 queries, 3 sources) | **~131 ms median** (cap 1.6 s) |
| Same practice test, plain per-query Dijkstra baseline | 127,793 ms — grouped solver is **~977× faster** |
| Max-size synthetic (25,000 nodes, 60,000 edges, 50,000 queries, 3 sources, weights ≤ 10^12) | **441 ms** (cap 1.65 s) |

## Correctness

- All 4 kit examples match their reference outputs byte-for-byte.
- 300 random small graphs verified against Floyd–Warshall; 60 random
  medium graphs verified against an independent slow Dijkstra; targeted
  cases cover zero-weight cycles, self-loops, parallel edges (lightest
  first/middle/last), unreachable targets, `s == t`, duplicate queries,
  chains against id order, M = 0, and totals past 2^53.

See [BUILD-NOTES.md](BUILD-NOTES.md) for full design notes and test results.
