# Topological Order Blitz: Fastest Python 3.13 Solver

[![make.fun ?? u-namduong-dev1809-topological-order-blitz-fastest-f441df50](https://make.fun/badge/u-namduong-dev1809-topological-order-blitz-fastest-f441df50.svg)](https://make.fun/bounty/u-namduong-dev1809-topological-order-blitz-fastest-f441df50?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-topological-order-blitz-fastest-f441df50)
[![rank](https://make.fun/badge/u-namduong-dev1809-topological-order-blitz-fastest-f441df50/t-hoshino0329/makefun-topo/rank.svg)](https://make.fun/bounty/u-namduong-dev1809-topological-order-blitz-fastest-f441df50/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-topological-order-blitz-fastest-f441df50)
[![reward](https://make.fun/badge/u-namduong-dev1809-topological-order-blitz-fastest-f441df50/t-hoshino0329/makefun-topo/reward.svg)](https://make.fun/bounty/u-namduong-dev1809-topological-order-blitz-fastest-f441df50?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-topological-order-blitz-fastest-f441df50)

Reads the single `.in` file in `/input` and writes the lexicographically smallest
topological order of every graph to `/output/<stem>.out`. Pure Python 3.13 standard
library, single file (`main.py`).

## Approach

- **Bulk parsing:** the whole file is read as bytes, then `list(map(int, data.split()))`
  converts every number in C. A cursor walks the list; each graph's edges are one slice
  paired as `zip(it, it)`.
- **Kahn's algorithm with a min-heap** (`heapq`): always emitting the smallest ready
  node gives the unique lexicographically smallest order.
- **Duplicate edges, no dedup:** every copy of `u -> v` is counted in `indeg[v]` and
  stored in `adj[u]`. All copies are decremented together when `u` is emitted, so `v`
  becomes ready at exactly the same moment as with deduplicated edges.
- **Low interpreter overhead:** plain lists for indegrees and adjacency, everything
  local inside `main()`, pre-bound `heappush`/`heappop`/`append`, the initial ready set
  built with `itertools.compress`, and the garbage collector disabled.
- **C-level output:** `' '.join(map(str, order))` per graph and a single write.

## Performance

Measured end to end, including interpreter startup (~0.2 s on the test machine):
the 1 MB practice input takes about 0.31 s, a random 50,000-node / 200,000-edge DAG
about 0.39 s, and a 7 MB file with 64 graphs about 0.72 s.

## License

MIT
