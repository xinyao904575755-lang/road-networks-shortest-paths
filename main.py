import os
import sys
from heapq import heappop, heappush

MASK = 8191
INF = 1 << 62


def solve(data):
    nums = list(map(int, data.split()))
    p = 0
    t = nums[p]
    p += 1
    out = []
    append_out = out.append
    for _ in range(t):
        n = nums[p]
        m = nums[p + 1]
        s = nums[p + 2]
        p += 3
        hubs = nums[p:p + s]
        p += s
        if m == 0:
            # No roads: only the hubs are reachable, all at distance 0.
            append_out(str(s) + " 0")
            continue
        adj = [[] for _ in range(n)]
        # One pass over the edge columns: the zip(it, it, it) grouper
        # walks a single C-made slice, so no second pass over the edges
        # and no (v, w) tuple is ever stored -- each edge becomes one
        # packed int (w << 13) | v in the adjacency list.
        it = iter(nums[p:p + 3 * m])
        p += 3 * m
        for u, v, w in zip(it, it, it):
            adj[u].append((w << 13) | v)
        dist = [INF] * n
        heap = []
        push = heappush
        for h in hubs:
            dist[h] = 0
            push(heap, h)
        cnt = 0
        total = 0
        pop = heappop
        mask = MASK
        adj_local = adj
        while heap:
            packed = pop(heap)
            d = packed >> 13
            u = packed & mask
            if d != dist[u]:
                continue
            cnt += 1
            total += d
            if cnt == n:
                break
            for e in adj_local[u]:
                v = e & mask
                nd = d + (e >> 13)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append_out(str(cnt) + " " + str(total))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = "/input"
    out_dir = "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    in_name = None
    for name in names:
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is not None:
        with open(os.path.join(in_dir, in_name), "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        out_name = in_name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "wb") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.buffer.write(solve(data))


if __name__ == "__main__":
    main()
