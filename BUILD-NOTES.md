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

## Fix round 2 — real improvement pass (2026-12-09, commit bcc769f)

Local check on b2e2a9d passed everything EXCEPT `thinking_revised` ("no
file takes its final content from 2 or more messages that write or edit
it: the entrypoint main.py takes its final content from 1 message that
writes or edits it"). The check's fix text says to run the entry with the
kit's local grader, edit the code to improve it, then bundle and submit
again — so this round made one genuine, measured solver improvement.

### Grader (kit local, `--driver process`, real Python 3.13.7)
- No Docker on this VM and no python3.13 on PATH, so Python 3.13.7 was
  built from the official python.org tarball into
  `~/workspace/py313-build/install` (configure + make -j2 + make install;
  first attempt in /tmp died with a runtime restart, rebuilt under
  ~/workspace so it survives restarts).
- Before (b2e2a9d): **4/4 passed, score 100**,
  result_sha256 31e3d696c002ddd51dd0f6ac235608f9c7226aed3cdf96ef99fe1fe5e890cd64.
- After (bcc769f): **4/4 passed, score 100**,
  result_sha256 f518009ac4fe7114ea7bf6366f507073c1e5d6a9503ef571ab6277167fe113f3.
  (Node-version note in the grader output: result_sha256 differs from the
  server's because this machine runs Node 24.22.1 vs the server's 26.13.1;
  that moves only the hash, not the entry's score.)

### What changed in main.py (and why)
Profiling showed the Dijkstra heap work + query grouping + parse loops
dominate; three candidate micro-opts were tried first and REJECTED as
noise-level (list-of-lists adjacency: slower; target-stamp array instead
of per-pop dict get: no gain; strided-slice CSR build alone: ~3%):
1. **Token-slice parsing**: edges/queries converted with strided slices
   (`data[3:3+3*m:3]` etc.) + `map(int, ...)` instead of indexing one
   flat int list; queries grouped with `setdefault` in a single `zip`
   pass (micro-benchmark: grouping 50k queries 24.9 -> 20.0 ms).
2. **Dial's algorithm (circular buckets) for small weights**: when
   `max_w <= 64` and `max_w * N <= 2,000,000`, bucket append/pop replaces
   heap push/pop. All labels in flight lie within `[dcur, dcur+max_w]`,
   so `max_w + 1` buckets suffice; stale entries are skipped via
   `dist[u] != dcur`. The heap path is unchanged for all other graphs.
   This targets the hidden many-ties test (weights 0/1/2 + 8 shortcuts
   up to 64). Gate analysis: no other hidden test has small weights
   with a long sparse chain (chain test weights are 1e11-1e12, grid
   1-1000, random sparse up to 1e9, mixed up to 1e12), so the bucket
   scan stays bounded on the actual suite.
- Semantics unchanged: exact integers, same early stop, same grouping,
  same CSR adjacency; Dial is exact Dijkstra with a different queue.

### Benchmarks (this VM, Python 3.13.7, wall time incl. startup, median of 5 interleaved runs)
- p1-practice: BEFORE **120.0 ms** -> AFTER **113.8 ms** (-5.2%).
- Ties-like synthetic (grid + random, weights 0/1/2, 12,345 nodes,
  35,249 edges, 10,000 queries, 3 sources): BEFORE **138.1 ms** ->
  AFTER **94.2 ms** (-31.8%).
- Max-size synthetic (25k nodes / 60k edges / 50k queries, 3 sources):
  272.3 -> 267.4 ms (no slower). Fan-out synthetic: 141.2 -> 133.9 ms
  (no slower). Earlier 7-round medians agreed (practice 120.6 -> 111.4).

### Re-tests after the edit (all vs independent references)
- All 4 kit examples byte-for-byte vs `examples/reference/*.out`: MATCH.
- 300 random small graphs (n <= 12, zero weights, self-loops, parallel
  edges; half with tiny weights to force the Dial path) vs
  Floyd-Warshall: 0 fails.
- 60 random medium graphs (n 50-400, m <= 1500; a third small-weight)
  vs an independent dict-based slow Dijkstra: 0 fails.
- 21 targeted cases, all OK: huge-weight chain (total > 2^53, shortcut
  weight 1), chain against id order, zero-weight cycle, M = 0, parallel
  edges lightest first/middle/last, self-loop with s == t, single node,
  fully unreachable, all-zero weights, max_w exactly 64 chain, max_w 65
  (falls back to heap), zero + 64 mix, answers 10^9+1 / 2^31 / 2e13,
  longer-path-lighter, lightest-edge-first-misses, first-reached-heavier,
  source with no edge out, one target from three sources.
- The same stress suite run against the ORIGINAL b2e2a9d main.py also
  gives 0 fails, validating the harness itself.
- Nothing submitted (coordinator submits later). No fee paid, no coin
  launched, no real funds spent. No secret-loader stub used anywhere.

### New commit
- `bcc769f452b37f64538b7d93051205956a2dc551` — pushed to origin, remote
  HEAD verified equal via `git ls-remote`.
