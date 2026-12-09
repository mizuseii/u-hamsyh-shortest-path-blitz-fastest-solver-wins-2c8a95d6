"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.

Design (speed-first, exact integers throughout):
  * One Dijkstra per distinct query source, grouped by source, with
    early stop as soon as every target of that source is settled.
  * CSR adjacency (two flat arrays) for a tight relaxation loop.
  * A single dist list + version-stamp array, so per-source setup is
    O(reach), not O(N) -- critical for the many-sources test.
  * Fast byte-split integer parsing; single joined-string output.
  * No floats anywhere: exact Python ints (answers can exceed 2**53).

Input/output dirs are overridable only via MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR for local testing; in grading they default to
/input and /output.
"""

import os
from heapq import heappop, heappush


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    case_id = names[0][:-3]  # strip ".in"
    with open(os.path.join(in_dir, names[0]), "rb") as f:
        data = f.read().split()
    nums = list(map(int, data))
    del data

    n = nums[0]
    m = nums[1]
    q = nums[2]

    # Queries start at index 3 + 3*m; answers default -1 (unreachable).
    ans = [-1] * q
    qb = 3 + 3 * m

    if m == 0:
        # No edges: only s == t is reachable, with distance 0.
        for i in range(q):
            j = qb + 2 * i
            if nums[j] == nums[j + 1]:
                ans[i] = 0
    else:
        # ---- Build CSR adjacency: off[u]..off[u+1] holds u's edges ----
        deg = [0] * n
        for i in range(m):
            deg[nums[3 + 3 * i]] += 1
        off = [0] * (n + 1)
        s = 0
        for u in range(n):
            s += deg[u]
            off[u + 1] = s
        to = [0] * m
        wt = [0] * m
        cur = off[:-1][:]  # write cursor per node
        for i in range(m):
            b = 3 + 3 * i
            u = nums[b]
            p = cur[u]
            cur[u] = p + 1
            to[p] = nums[b + 1]
            wt[p] = nums[b + 2]
        del cur, deg

        # ---- Group queries by source; targets -> query indices ----
        by_src = {}
        for i in range(q):
            j = qb + 2 * i
            src = nums[j]
            tgt = nums[j + 1]
            d = by_src.get(src)
            if d is None:
                by_src[src] = {tgt: [i]}
            else:
                lst = d.get(tgt)
                if lst is None:
                    d[tgt] = [i]
                else:
                    lst.append(i)
        del nums

        dist = [0] * n
        seen = [0] * n
        stamp = 0
        push = heappush
        pop = heappop

        for src, tgts in by_src.items():
            stamp += 1
            remaining = len(tgts)
            dist[src] = 0
            seen[src] = stamp
            heap = [(0, src)]
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue  # stale heap entry
                lst = tgts.get(u)
                if lst is not None:
                    for i in lst:
                        ans[i] = d
                    remaining -= 1
                    if remaining == 0:
                        break
                # Relax u's outgoing edges.
                du = d
                for e in range(off[u], off[u + 1]):
                    v = to[e]
                    nd = du + wt[e]
                    if seen[v] != stamp or nd < dist[v]:
                        dist[v] = nd
                        seen[v] = stamp
                        push(heap, (nd, v))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write("\n".join(map(str, ans)) + "\n")


if __name__ == "__main__":
    main()
