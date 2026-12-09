# Build Notes — Shortest Path Blitz

Bounty: `u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`
Repo: https://github.com/mizuseii/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6
Built: 2026-12-09 (WIB), Python 3.13 target, tested locally on Python 3.12.3.

## Design choices

- **Grouped Dijkstra**: queries grouped by source (`dict` source -> target ->
  query indices); one Dijkstra per distinct source. This is the dominant
  win: the practice test has 10,000 queries but only 3 sources.
- **Early stop**: each source's Dijkstra stops the moment its last distinct
  target is popped with a final distance. Never searches past the last
  target asked.
- **CSR adjacency**: edges stored in two flat arrays (`to`, `wt`) with an
  offset array, built in two linear passes. Tight inner loop, no per-edge
  tuple unpacking, no per-node list objects.
- **Version stamps**: one `dist` list + one `seen` stamp list shared across
  all sources; per-source setup is O(reach), not O(N). This matters for the
  hidden many-sources test (291 sources over ~18k nodes): a fresh `[INF]*N`
  per source would cost 291 x 18k allocations.
- **Exact ints, no floats**: all distances are Python ints; answers can
  reach ~1.09e16 (> 2^53), so float arithmetic is never used.
- **Fast I/O**: `read().split()` + `map(int, ...)` into one int list;
  answers written as one `"\n".join(map(str, ans))`.
- **M = 0 fast path**: no adjacency built, no Dijkstra; s == t -> 0 else -1.
- **Local testing only**: input/output dirs overridable via
  `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` env vars; in grading these are
  unset and the program uses `/input` and `/output`. No network, no secrets,
  stdlib only (`os`, `heapq`).
- **No 0-1 BFS / Dial buckets**: plain heapq Dijkstra is the proven
  reference for weights up to 1e12; the win comes from constant factors
  and grouping, not a different algorithm.

## Test results

### Kit examples (byte-for-byte vs reference, trailing-newline normalized)
- ex1-brief: MATCH (35 ms)
- ex2-edges: MATCH (32 ms)
- ex3-single: MATCH (31 ms)
- p1-practice: MATCH (141 ms first run)

### Stress tests (all vs independent references)
- 300 random small graphs (n <= 12, zero weights, self-loops, parallel
  edges, weights up to 1e12) vs Floyd–Warshall: 0 fails.
- 60 random medium graphs (n 50–400, m <= 1500) vs an independent
  dict-based slow Dijkstra: 0 fails.
- 9 targeted cases: huge-weight chain (total > 2^53, shortcut weight 1),
  chain against id order, zero-weight cycle, M = 0, parallel edges with
  lightest first/middle/last, self-loop with s == t, single node, fully
  unreachable: all OK.

### Benchmarks (this VM, wall time incl. Python startup)
- p1-practice, grouped main.py, 5 runs: 125.7 / 129.5 / 155.5 / 130.9 /
  133.6 ms → **median 130.9 ms** (cap 1.6 s; reference on graders: 0.38 s).
- p1-practice, plain per-query Dijkstra baseline (fresh dist list per
  query, early stop at its own target), 1 run: **127,792.9 ms** →
  grouped solver is **~977x faster**.
- Max-size synthetic (N=25000, M=60000, Q=50000, 3 sources, weights up
  to 1e12, random graph): **441.4 ms**, 50,000 answers, 25 random queries
  spot-checked against slow Dijkstra: OK. Comfortably under the 1.65 s cap.

## Repo checks
- main.py at repo root; README with 3 make.fun badges (each verified
  HTTP 200 before inclusion) + referral link https://make.fun/?ref=nzf9nzj2.
- Full MIT LICENSE; .makefun/owner.json with the claim wallet.
- About description + homepage + `makefun` topic set via `gh repo edit`.
- Repo size well under 1 MiB; no compiled/binary/generated files, no secrets.
