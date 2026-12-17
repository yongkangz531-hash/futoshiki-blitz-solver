import os
import sys

# Futoshiki solver: bitmask domains (bit v = value v still possible),
# queue-driven propagation (singleton removes from row/column, each
# inequality pushes the other cell's bound), hidden singles in every
# row/column, then branch on the cell with fewest values left.

_PEERS = {}
_UNITS = {}


def _tables(n):
    t = _PEERS.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                peers.append(
                    [r * n + cc for cc in range(n) if cc != c]
                    + [rr * n + c for rr in range(n) if rr != r]
                )
        units = [[r * n + c for c in range(n)] for r in range(n)]
        units += [[r * n + c for r in range(n)] for c in range(n)]
        t = (peers, units)
        _PEERS[n] = t
    return t


def solve(n, givens, less, greater):
    """less[i]: cells that must be > i. greater[i]: cells that must be < i."""
    nn = n * n
    full = (1 << (n + 1)) - 2
    peers, units = _tables(n)
    dom = [full] * nn
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << g

    def propagate(dom, queue):
        # queue: cells whose domain just shrank (or all cells initially).
        inq = bytearray(nn)
        for i in queue:
            inq[i] = 1
        while True:
            while queue:
                i = queue.pop()
                inq[i] = 0
                d = dom[i]
                if not d:
                    return False
                if d & (d - 1) == 0:
                    for p in peers[i]:
                        pd = dom[p]
                        if pd & d:
                            nd = pd & ~d
                            if not nd:
                                return False
                            dom[p] = nd
                            if not inq[p]:
                                inq[p] = 1
                                queue.append(p)
                lo = (d & -d).bit_length() - 1
                hi = d.bit_length() - 1
                if less[i]:
                    keep = full & ~((1 << (lo + 1)) - 1)
                    for g in less[i]:
                        gd = dom[g]
                        nd = gd & keep
                        if nd != gd:
                            if not nd:
                                return False
                            dom[g] = nd
                            if not inq[g]:
                                inq[g] = 1
                                queue.append(g)
                if greater[i]:
                    keep = (1 << hi) - 1
                    for s in greater[i]:
                        sd = dom[s]
                        nd = sd & keep
                        if nd != sd:
                            if not nd:
                                return False
                            dom[s] = nd
                            if not inq[s]:
                                inq[s] = 1
                                queue.append(s)
            # Hidden singles: a value that fits in one cell of a row/column
            # must go there.
            changed = False
            for unit in units:
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                singles = once & ~twice
                if singles:
                    for i in unit:
                        d = dom[i]
                        hit = d & singles
                        if hit and hit != d:
                            dom[i] = hit
                            changed = True
                            if not inq[i]:
                                inq[i] = 1
                                queue.append(i)
            if not changed:
                return True

    degree = [len(less[i]) + len(greater[i]) for i in range(nn)]

    def search(dom):
        # Pick the open cell with the fewest values (MRV); break ties
        # toward the cell tied into the most inequalities.
        best = -1
        best_cnt = n + 1
        best_deg = -1
        for i, d in enumerate(dom):
            c = d.bit_count()
            if 1 < c < best_cnt or (c == best_cnt and degree[i] > best_deg):
                best_cnt = c
                best_deg = degree[i]
                best = i
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best]):
                r = search(nd)
                if r is not None:
                    return r
        return None

    if not propagate(dom, list(range(nn))):
        return None
    return search(dom)


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(indir)[0]
    with open(os.path.join(indir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        givens = nums[pos:pos + nn]
        pos += nn
        less = [[] for _ in range(nn)]
        greater = [[] for _ in range(nn)]
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            a = r1 * n + c1
            b = r2 * n + c2
            less[a].append(b)
            greater[b].append(a)
        dom = solve(n, givens, less, greater)
        vals = [str(d.bit_length() - 1) for d in dom]
        for r in range(n):
            out.append(" ".join(vals[r * n:(r + 1) * n]))
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
