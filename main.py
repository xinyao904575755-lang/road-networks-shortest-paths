"""Fastest Python shortest paths: multi-source Dijkstra over flat CSR arrays.

Reads T weighted directed maps from /input/<id>.in and writes one
"<reachable-count> <distance-sum>" line per map to /output/<id>.out.
Standard library only; runs as `python3 -P -s main.py`.
"""

import os
from _heapq import heappop, heappush
from itertools import accumulate

INF = 1 << 62
SHIFT = 13  # 2**13 = 8192 > max nodes (5000); heap entries pack as (dist << 13) | node
MASK = 8191


def main():
    inpath = None
    cid = None
    for name in os.listdir("/input"):
        if name.endswith(".in"):
            inpath = "/input/" + name
            cid = name[:-3]
            break
    with open(inpath, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    p = 1  # nums[0] is T
    out = []
    append_out = out.append
    t = nums[0]
    for _ in range(t):
        n = nums[p]
        m = nums[p + 1]
        s = nums[p + 2]
        p += 3
        hubs = nums[p:p + s]
        p += s
        if m == 0:
            # No roads: only the hubs are reachable, all at distance 0.
            append_out(f"{s} 0")
            continue
        if s == n:
            # Every node is a hub: every distance is 0.
            p += 3 * m
            append_out(f"{n} 0")
            continue
        # Strided slices straight from the flat int list: no edge copy.
        us = nums[p:p + 3 * m:3]
        vs = nums[p + 1:p + 3 * m:3]
        ws = nums[p + 2:p + 3 * m:3]
        p += 3 * m
        # Counting-sort build of the CSR adjacency: pos[u] is the start
        # offset of u's outgoing roads in the flat to/wt arrays.
        deg = [0] * n
        for u in us:
            deg[u] += 1
        pos = [0, *accumulate(deg)]
        nxt = pos[:n]
        to = [0] * m
        wt = [0] * m
        for u, v, w in zip(us, vs, ws):
            i = nxt[u]
            to[i] = v
            wt[i] = w
            nxt[u] = i + 1
        # Multi-source Dijkstra from all hubs at once. Heap entries are
        # single packed ints, so no tuples are allocated on push/pop.
        # A node is counted the moment it is settled (popped with its final
        # distance), which is exactly once per reachable node.
        dist = [INF] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heappush(heap, h)
        cnt = 0
        total = 0
        while heap:
            e = heappop(heap)
            d = e >> SHIFT
            u = e & MASK
            if d != dist[u]:
                continue
            cnt += 1
            total += d
            for i in range(pos[u], pos[u + 1]):
                v = to[i]
                nd = d + wt[i]
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd << SHIFT) | v)
        append_out(f"{cnt} {total}")
    with open("/output/" + cid + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


main()
