"""32 Road Networks: Fastest Python Shortest Paths.

Multi-source Dijkstra over all of a map's hubs at once.

Method (standard library only):
  1. Read the whole input file as bytes and convert every number at once
     with list(map(int, data.split())).
  2. Adjacency is a list of lists of packed ints: one edge is a single int
     (w << 13) | v (v < 8192, w <= 10**6). The lists are built in one pass
     over the edge columns, grouped with the zip(it, it, it) grouper over a
     single slice, so the build is a C-speed slice plus one tight loop.
  3. Dijkstra from all hubs at once, heap entries packed as a single int
     (dist << 13) | node, stale entries skipped by comparing against the
     settled distance. A node is counted and its distance added to the sum
     the moment it is settled.

Reads /input/<id>.in, writes /output/<id>.out (stdin/stdout fallback for
local development only). Deterministic: two runs write identical bytes.
"""
import sys
import os
from heapq import heappush, heappop

INF = 1 << 62


def solve_maps(nums):
    out = []
    i = 0
    T = nums[0]
    i = 1
    for _ in range(T):
        N, M, S = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        hubs = nums[i:i + S]
        i += S
        adj = [[] for _ in range(N)]
        e3 = 3 * M
        it = iter(nums[i:i + e3])
        i += e3
        for u, v, w in zip(it, it, it):
            adj[u].append((w << 13) | v)
        dist = [INF] * N
        h = []
        push = heappush
        for s in hubs:
            dist[s] = 0
            push(h, s)
        pop = heappop
        cnt = 0
        tot = 0
        while h:
            e = pop(h)
            d = e >> 13
            v = e & 8191
            if d != dist[v]:
                continue
            cnt += 1
            tot += d
            for code in adj[v]:
                nd = d + (code >> 13)
                nv = code & 8191
                if nd < dist[nv]:
                    dist[nv] = nd
                    push(h, (nd << 13) | nv)
        out.append(f"{cnt} {tot}")
    return "\n".join(out) + "\n"


def main():
    names = []
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        pass
    if names:
        cid = names[0][:-3]
        with open("/input/" + names[0], "rb") as f:
            data = f.read()
        nums = list(map(int, data.split()))
        res = solve_maps(nums)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + cid + ".out", "w") as f:
            f.write(res)
    else:
        data = sys.stdin.buffer.read()
        nums = list(map(int, data.split()))
        sys.stdout.write(solve_maps(nums))


if __name__ == "__main__":
    main()
