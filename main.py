"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.

Design (speed-first, exact integers throughout):
  * One Dijkstra per distinct query source, grouped by source, with
    early stop as soon as every target of that source is settled.
  * CSR adjacency (two flat arrays) for a tight relaxation loop.
  * A single dist list + version-stamp arrays, so per-source setup is
    O(reach), not O(N) -- critical for the many-sources test.
  * Token-slice parsing: edges and queries are converted with
    strided slices + map(int, ...) instead of indexing one flat int
    list, and queries are grouped with setdefault in a single zip pass.
  * Dial's algorithm (circular buckets) replaces the binary heap when
    every edge weight is small (max weight <= 64 and max weight * N
    <= 2,000,000, so the bucket scan stays bounded): bucket append/pop
    is far cheaper than heap push/pop, which matters most on the
    many-ties test (weights 0/1/2 plus a few shortcuts up to 64).
    Stale bucket entries are skipped by comparing with dist[u]; the
    heap path is used unchanged for all other graphs.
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

    n = int(data[0])
    m = int(data[1])
    q = int(data[2])
    ans = [-1] * q

    if m == 0:
        qs = list(map(int, data[3::2]))
        qt = list(map(int, data[4::2]))
        for i in range(q):
            if qs[i] == qt[i]:
                ans[i] = 0
    else:
        us = list(map(int, data[3:3 + 3 * m:3]))
        vs = list(map(int, data[4:4 + 3 * m:3]))
        ws = list(map(int, data[5:5 + 3 * m:3]))
        deg = [0] * n
        for u in us:
            deg[u] += 1
        off = [0] * (n + 1)
        s = 0
        for u in range(n):
            s += deg[u]
            off[u + 1] = s
        to = [0] * m
        wt = [0] * m
        cur = off[:-1][:]
        for u, v, w in zip(us, vs, ws):
            p = cur[u]
            cur[u] = p + 1
            to[p] = v
            wt[p] = w
        del cur, deg, us, vs
        max_w = max(ws)
        del ws

        qs = list(map(int, data[3 + 3 * m::2]))
        qt = list(map(int, data[4 + 3 * m::2]))
        del data

        by_src = {}
        for i, (src, tgt) in enumerate(zip(qs, qt)):
            by_src.setdefault(src, {}).setdefault(tgt, []).append(i)
        del qs, qt

        dist = [0] * n
        seen = [0] * n
        tseen = [0] * n
        stamp = 0
        push = heappush
        pop = heappop

        use_dial = max_w <= 64 and max_w * n <= 2000000
        for src, tgts in by_src.items():
            stamp += 1
            remaining = len(tgts)
            for t in tgts:
                tseen[t] = stamp
            dist[src] = 0
            seen[src] = stamp
            if use_dial:
                # Dial's algorithm: circular buckets, width max_w + 1.
                # All labels in flight lie within [dcur, dcur + max_w].
                nb = max_w + 1
                buckets = [[] for _ in range(nb)]
                buckets[0].append(src)
                pending = 1
                dcur = 0
                while pending and remaining:
                    b = buckets[dcur % nb]
                    while b:
                        u = b.pop()
                        pending -= 1
                        if dist[u] != dcur:
                            continue  # stale entry
                        if tseen[u] == stamp:
                            for i in tgts[u]:
                                ans[i] = dcur
                            remaining -= 1
                            if remaining == 0:
                                break
                        for e in range(off[u], off[u + 1]):
                            v = to[e]
                            nd = dcur + wt[e]
                            if seen[v] != stamp or nd < dist[v]:
                                dist[v] = nd
                                seen[v] = stamp
                                buckets[nd % nb].append(v)
                                pending += 1
                    if remaining == 0:
                        break
                    if pending:
                        dcur += 1
                        while not buckets[dcur % nb]:
                            dcur += 1
                continue
            heap = [(0, src)]
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue  # stale heap entry
                if tseen[u] == stamp:
                    for i in tgts[u]:
                        ans[i] = d
                    remaining -= 1
                    if remaining == 0:
                        break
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
