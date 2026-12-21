import gc
import os
from heapq import heappush, heappop, heapify
from itertools import compress
from operator import not_


def main():
    gc.disable()
    name = os.listdir('/input')[0]
    with open('/input/' + name, 'rb') as f:
        vals = list(map(int, f.read().split()))
    pos = 1
    out = []
    for _ in range(vals[0]):
        n = vals[pos]
        m = vals[pos + 1]
        pos += 2
        end = pos + 2 * m
        it = iter(vals[pos:end])
        pos = end

        # Duplicate edges are counted in both indeg and adj: all copies are
        # decremented together when u is popped, so v becomes ready exactly
        # when its last distinct predecessor is emitted (same as deduped).
        indeg = [0] * n
        adj = [[] for _ in range(n)]
        for u, v in zip(it, it):
            adj[u].append(v)
            indeg[v] += 1

        heap = list(compress(range(n), map(not_, indeg)))
        heapify(heap)
        order = []
        push = heappush
        pop = heappop
        app = order.append
        while heap:
            u = pop(heap)
            app(u)
            for v in adj[u]:
                d = indeg[v] - 1
                indeg[v] = d
                if not d:
                    push(heap, v)
        out.append(' '.join(map(str, order)))

    os.makedirs('/output', exist_ok=True)
    stem = name[:-3] if name.endswith('.in') else name
    with open('/output/' + stem + '.out', 'w', newline='\n') as f:
        f.write('\n'.join(out))
        f.write('\n')


main()
