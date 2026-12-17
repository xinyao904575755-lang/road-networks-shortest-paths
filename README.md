# 32 Road Networks: Fastest Python Shortest Paths

[![competition](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/xinyao904575755-lang/road-networks-shortest-paths/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/xinyao904575755-lang/road-networks-shortest-paths/reward.svg)

Entry for the [make.fun bounty](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5):
for each of up to 32 weighted directed road networks, count the nodes
reachable from the nearest of up to 10 start hubs and sum their shortest
distances — in pure Python, under 0.75 s per test.

## Method (`main.py`, standard library only)

1. Read the whole input file as bytes and convert every number at once
   with `list(map(int, data.split()))`.
2. Adjacency is flat CSR arrays built by counting sort: the edge columns
   come from strided slices straight off the flat int list (no edge copy),
   out-degrees are counted in one pass, prefix sums give each node's start
   offset, and a second pass scatters the neighbours and weights into two
   flat arrays — no tuples, no per-edge allocations.
3. One multi-source Dijkstra from all of a map's hubs at once, heap entries
   packed as a single int `(dist << 13) | node` via `_heapq` directly (no
   `heapq` module compile), stale entries skipped by comparing against the
   settled distance. A node is counted and its distance added to the sum
   the moment it is settled. Maps with no roads, or where every node is a
   hub, answer directly without building a graph.

## Local benchmarks (this VM, Python 3.12, CPU median of 11 runs)

| test | roads | CPU |
| --- | --- | --- |
| practice (20 maps) | 44,389 | ~107 ms |
| largest map (5,000 nodes / 25,000 roads / 10 hubs, + fillers) | 75,000 | ~135 ms |
| 32 maps | 37,435 | ~86 ms |
| chains with shortcuts | 61,496 | ~109 ms |
| dense maps (300 nodes / 25,000 roads) | 75,000 | ~113 ms |
| zero-weight maps | 27,971 | ~75 ms |
| long roads (weights 700k–1M) | 50,000 | ~105 ms |
| grids (~5,000 nodes) | 35,540 | ~91 ms |
| sparse maps | 55,776 | ~97 ms |

Solve time is ~0.8x a plain reference Dijkstra (tuple heap entries,
list-of-lists of `(v, w)` built in a Python loop) on the same inputs.
All cases run far under the 0.75 s cap. The program reads
`/input/<id>.in` and writes `/output/<id>.out`; two runs write identical
bytes.
