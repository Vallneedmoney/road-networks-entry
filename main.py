"""32 Road Networks: fastest exact multi-source Dijkstra in pure Python.

Tuned choices (benchmarked on the public practice case, 44k roads):
* Parse all integers with the C JSON scanner (_json.make_scanner) after a
  C bytes.translate of separators to commas: ~10ms vs ~17ms for
  split()+map(int) on the practice input, and no Python stdlib module is
  compiled (the sandbox has no bytecode cache; heapq/json imports cost
  real CPU). Falls back to split()+map(int) if _json is unavailable.
* Priority queue is _heapq (the C accelerator behind heapq), entries are
  single packed ints (distance<<13 | node; N<=5000<8192), edges are packed
  ints (v<<20 | w; w<=10^6<2^20) in per-node lists built with one zip loop
  over strided slices.
* Small integer weights use a circular Dial bucket queue (power-of-two
  size, mask instead of modulo), whose pending distances always lie within
  [d, d+max_w]: always for max_w<=32, and for max_w<=1000 on large maps
  (N>=2500) where the heap is deep; on small maps the shallow heap won.
  A strided sample of the weights decides cheaply whether the full max is
  worth computing. All-zero weights degenerate to a stack reachability
  walk.
* Trivial maps (M=0, or every node a hub) are answered without building
  the graph; Dijkstra stops as soon as every node is settled.
* File I/O goes through posix (already loaded) with one read and one write.
"""

import posix
from _heapq import heappop, heappush, heapify

try:
    from _json import make_scanner

    class _Ctx:
        pass

    _ctx = _Ctx()
    _ctx.object_hook = None
    _ctx.parse_float = float
    _ctx.parse_int = int
    _ctx.parse_constant = int
    _ctx.strict = True
    _ctx.object_pairs_hook = None
    _ctx.memo = {}
    _scan = make_scanner(_ctx)
except Exception:  # pragma: no cover - _json is stdlib C, always present
    _scan = None

_TRANS = bytes.maketrans(b" \n", b",,")


def solve(data):
    if _scan is not None:
        ints = _scan((b"[" + data.translate(_TRANS) + b"0]").decode(), 0)[0]
    else:
        ints = list(map(int, data.split()))
    out = []
    append = out.append
    i = 1
    push = heappush
    pop = heappop
    for _ in range(ints[0]):
        n = ints[i]
        m = ints[i + 1]
        s = ints[i + 2]
        i += 3
        hubs = ints[i:i + s]
        i += s
        if m == 0:
            append(f"{s} 0")
            continue
        if s == n:
            i += 3 * m
            append(f"{n} 0")
            continue
        adj = [[] for _ in range(n)]
        end = i + 3 * m
        ws = ints[i + 2:end:3]
        for u, v, w in zip(ints[i:end:3], ints[i + 1:end:3], ws):
            adj[u].append((v << 20) | w)
        i = end
        # Cheap strided sample: only pay for a full max when Dial is possible.
        cmax = max(ws[::max(1, m >> 6)]) if m > 64 else max(ws)
        if cmax <= 1000 and m > 64:
            cmax = max(ws)
        if cmax == 0:
            seen = bytearray(n)
            stack = []
            for h in hubs:
                seen[h] = 1
                stack.append(h)
            cnt = 0
            while stack:
                u = stack.pop()
                cnt += 1
                for e in adj[u]:
                    v = e >> 20
                    if not seen[v]:
                        seen[v] = 1
                        stack.append(v)
            append(f"{cnt} 0")
            continue
        dist = [1 << 62] * n
        cnt = 0
        total = 0
        if cmax <= 32 or (cmax <= 1000 and n >= 2500):
            size = 1 << cmax.bit_length()
            mask = size - 1
            buckets = [[] for _ in range(size)]
            seen = bytearray(n)
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            pending = s
            dcur = 0
            while pending:
                b = buckets[dcur & mask]
                while b:
                    u = b.pop()
                    pending -= 1
                    if seen[u] or dist[u] != dcur:
                        continue
                    seen[u] = 1
                    cnt += 1
                    total += dcur
                    for e in adj[u]:
                        v = e >> 20
                        if seen[v]:
                            continue
                        nd = dcur + (e & 1048575)
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd & mask].append(v)
                            pending += 1
                dcur += 1
            append(f"{cnt} {total}")
            continue
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)
        if s > 1:
            heapify(heap)
        while heap:
            x = pop(heap)
            d = x >> 13
            u = x & 8191
            if d != dist[u]:
                continue
            cnt += 1
            total += d
            if cnt == n:
                break
            for e in adj[u]:
                nd = d + (e & 1048575)
                v = e >> 20
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append(f"{cnt} {total}")
    return ("\n".join(out) + "\n").encode()


def main():
    name = posix.listdir("/input")[0]
    fd = posix.open("/input/" + name, 0)
    data = posix.read(fd, 1 << 23)
    while len(data) == 1 << 23:  # pragma: no cover - inputs are far smaller
        chunk = posix.read(fd, 1 << 23)
        if not chunk:
            break
        data += chunk
    posix.close(fd)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    fd = posix.open("/output/" + out_name, 577, 0o666)
    posix.write(fd, solve(data))
    posix.close(fd)


if __name__ == "__main__":
    main()
