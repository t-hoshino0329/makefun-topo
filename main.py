import gc
import os
from heapq import heappush, heappop
from itertools import repeat


def int_list_parser():
    # Use the C JSON scanner directly: same speed as json.loads, but avoids
    # importing the json package (which pulls in re, ~10+ ms of startup).
    try:
        from _json import make_scanner

        class Ctx:
            strict = True
            object_hook = object_pairs_hook = parse_constant = None
            parse_float = float
            parse_int = int
            memo = {}

        scan = make_scanner(Ctx())
        return lambda s: scan(s, 0)[0]
    except Exception:
        from json import loads
        return loads


def main():
    gc.disable()
    name = os.listdir('/input')[0]
    # Read straight into a buffer that already starts with '[' and turn the
    # trailing LF into ']' (saves two full-size copies vs concatenation).
    path = '/input/' + name
    buf = bytearray(os.path.getsize(path) + 1)
    buf[0] = 91                                   # '['
    with open(path, 'rb', buffering=0) as f:
        f.readinto(memoryview(buf)[1:])
    if buf[-1] == 10:
        buf[-1] = 93                              # trailing LF -> ']'
    else:
        buf.append(93)
    # Bulk parse: turn every separator into ',' and let the C JSON scanner
    # convert all integers in one call (faster than split() + map(int)).
    text = buf.translate(bytes.maketrans(b'\n ', b',,')).decode()
    vals = int_list_parser()(text)

    # Graph headers first (cheap): decide whether a shared label-string
    # table pays off (it does when several large graphs reuse the labels).
    graphs = []
    pos = 1
    total = maxn = 0
    for _ in range(vals[0]):
        n = vals[pos]
        end = pos + 2 + 2 * vals[pos + 1]
        graphs.append((n, pos + 2, end))
        pos = end
        total += n
        if n > maxn:
            maxn = n
    # Output formatting: str(list) renders all ints in one C pass, so
    # str(order)[1:-1].replace(',', '') beats ' '.join(map(str, order)).
    # With several large graphs a shared label table is cheaper still.
    if total > maxn + (maxn >> 1):
        label = list(map(str, range(maxn))).__getitem__

        def fmt(order):
            return ' '.join(map(label, order))
    else:
        def fmt(order):
            return str(order)[1:-1].replace(',', '')

    push = heappush
    pop = heappop
    out = []
    for n, start, end in graphs:
        if start == end:
            # m == 0: every node is ready from the start -> 0, 1, ..., n-1.
            out.append(fmt(list(range(n))))
            continue
        it = iter(vals[start:end])
        # Duplicate edges are counted in both indeg and adj: all copies are
        # decremented together when u is emitted, so v becomes ready exactly
        # when its last distinct predecessor is emitted (same as deduped).
        indeg = [0] * (n + 1)          # indeg[n] == 0 is a scan sentinel
        adj = [[] for _ in repeat(None, n)]
        for u, v in zip(it, it):
            adj[u].append(v)
            indeg[v] += 1

        # Kahn, smallest ready node first. p is the smallest ready node >= p
        # (found by a C-level scan); nodes that become ready below p go to a
        # heap. The next node is min(heap top, p), so far fewer heap ops:
        # emit p, then drain heap entries below the new p.
        find = indeg.index
        heap = []
        order = []
        app = order.append
        p = find(0)
        while p < n:
            u = p
            p = find(0, p + 1)
            app(u)
            for v in adj[u]:
                d = indeg[v] - 1
                indeg[v] = d
                if not d and v < p:
                    push(heap, v)
            while heap and heap[0] < p:
                u = pop(heap)
                app(u)
                for v in adj[u]:
                    d = indeg[v] - 1
                    indeg[v] = d
                    if not d and v < p:
                        push(heap, v)
        out.append(fmt(order))

    os.makedirs('/output', exist_ok=True)
    stem = name[:-3] if name.endswith('.in') else name
    with open('/output/' + stem + '.out', 'w', newline='\n') as f:
        f.write('\n'.join(out))
        f.write('\n')


main()
