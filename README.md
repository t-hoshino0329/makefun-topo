# Topological Order Blitz: Fastest Python 3.13 Solver

[![make.fun ?? u-namduong-dev1809-topological-order-blitz-fastest-f441df50](https://make.fun/badge/u-namduong-dev1809-topological-order-blitz-fastest-f441df50.svg)](https://make.fun/bounty/u-namduong-dev1809-topological-order-blitz-fastest-f441df50?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-topological-order-blitz-fastest-f441df50)
[![rank](https://make.fun/badge/u-namduong-dev1809-topological-order-blitz-fastest-f441df50/t-hoshino0329/makefun-topo/rank.svg)](https://make.fun/bounty/u-namduong-dev1809-topological-order-blitz-fastest-f441df50/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-topological-order-blitz-fastest-f441df50)
[![reward](https://make.fun/badge/u-namduong-dev1809-topological-order-blitz-fastest-f441df50/t-hoshino0329/makefun-topo/reward.svg)](https://make.fun/bounty/u-namduong-dev1809-topological-order-blitz-fastest-f441df50?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-topological-order-blitz-fastest-f441df50)

Reads the single `.in` file in `/input` and writes the lexicographically smallest
topological order of every graph to `/output/<stem>.out`. Pure Python 3.13 standard
library, single file (`main.py`).

## Approach

- **Bulk parsing via the C JSON scanner:** the file is read with `readinto` into a
  `bytearray` pre-seeded with `[` (trailing LF becomes `]`), then `translate`d so every separator
  becomes `,`, wrapped in `[...]`, and parsed by `_json.make_scanner` in one C call
  (~30% faster than `split()` + `map(int)`, without importing `json`/`re`; falls back to
  `json.loads`). Each graph's edges are one slice paired as `zip(it, it)`.
- **Kahn's algorithm, pointer + heap hybrid:** always emitting the smallest ready node
  gives the unique lexicographically smallest order. A scan pointer `p` finds the next
  zero-indegree label with C-level `list.index(0, p)`; only nodes that become ready
  *below* `p` go into a `heapq` heap, and each step emits `min(heap top, p)`. This
  skips most heap operations.
- **m = 0 fast path:** the answer is `0..n-1`; no adjacency or indegree work at all.
- **C-level output:** `str(order)[1:-1].replace(',', '')` (list repr renders all ints in
  one C pass, ~40% faster than `' '.join(map(str, order))`); when several large graphs
  are present, label strings are built once and reused via `map(table.__getitem__, order)`.
- **Duplicate edges, no dedup:** every copy of `u -> v` is counted in `indeg[v]` and
  stored in `adj[u]`. All copies are decremented together when `u` is emitted, so `v`
  becomes ready at exactly the same moment as with deduplicated edges.
- **Low interpreter overhead:** plain lists for indegrees and adjacency, everything
  local inside `main()`, pre-bound `heappush`/`heappop`/`append`, and the garbage
  collector disabled. All output is written in a single call.

## Performance

Fresh-process time excluding ~81 ms interpreter startup (test machine): the 1 MB
practice input takes ~88 ms (was ~101 ms), and a 10 MB batch of six 20k-50k-node
graphs with m = 4n takes ~626 ms with random labels (was ~740 ms) and ~562 ms when
labels follow edge direction (was ~734 ms).

## License

MIT
