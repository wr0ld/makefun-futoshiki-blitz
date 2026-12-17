import os
import sys

# Tables for 8-bit domain masks (bit v-1 set means value v is possible).
POP = [i.bit_count() for i in range(256)]
MINV = [0] * 256
MAXV = [0] * 256
for _m in range(1, 256):
    MINV[_m] = (_m & -_m).bit_length()
    MAXV[_m] = _m.bit_length()
# LE[v]: bits for values <= v ; GE[v]: bits for values >= v
LE = [0] + [(1 << v) - 1 for v in range(1, 10)]
GE = [0] + [0xFF ^ ((1 << (v - 1)) - 1) for v in range(1, 10)]

# peers/units depend only on n; a batch reuses them across puzzles.
_SHAPE = {}


def shape(n):
    got = _SHAPE.get(n)
    if got is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(ps))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        got = (peers, units)
        _SHAPE[n] = got
    return got


def solve(n, givens, ineq):
    """givens: list of n*n ints (0 = empty). ineq: list of (a, b), a < b.
    Returns list of n*n solved values."""
    nn = n * n
    full = (1 << n) - 1
    peers, units = shape(n)
    greater = [[] for _ in range(nn)]  # cells that must exceed i
    smaller = [[] for _ in range(nn)]  # cells that must be below i
    for a, b in ineq:
        greater[a].append(b)
        smaller[b].append(a)
    greater = [tuple(x) for x in greater]
    smaller = [tuple(x) for x in smaller]
    degree = [len(greater[i]) + len(smaller[i]) for i in range(nn)]

    dom0 = [full] * nn
    for i, g in enumerate(givens):
        if g:
            dom0[i] = 1 << (g - 1)

    def propagate(dom, queue):
        """Queue-driven propagation plus hidden singles, in place.
        Returns False on contradiction."""
        inq = 0
        stack = []
        for i in queue:
            if not inq >> i & 1:
                inq |= 1 << i
                stack.append(i)
        done_single = 0
        while True:
            while stack:
                i = stack.pop()
                inq &= ~(1 << i)
                m = dom[i]
                if m == 0:
                    return False
                if m & (m - 1) == 0 and not done_single >> i & 1:
                    done_single |= 1 << i
                    for p in peers[i]:
                        pm = dom[p]
                        if pm & m:
                            pm &= ~m
                            if pm == 0:
                                return False
                            dom[p] = pm
                            if not inq >> p & 1:
                                inq |= 1 << p
                                stack.append(p)
                if greater[i]:
                    # i < j  =>  j > min(i)
                    cut = LE[MINV[m]]
                    for j in greater[i]:
                        jm = dom[j]
                        if jm & cut:
                            jm &= ~cut
                            if jm == 0:
                                return False
                            dom[j] = jm
                            if not inq >> j & 1:
                                inq |= 1 << j
                                stack.append(j)
                if smaller[i]:
                    # k < i  =>  k < max(i)
                    cut = GE[MAXV[m]]
                    for k in smaller[i]:
                        km = dom[k]
                        if km & cut:
                            km &= ~cut
                            if km == 0:
                                return False
                            dom[k] = km
                            if not inq >> k & 1:
                                inq |= 1 << k
                                stack.append(k)
            # Hidden singles: a value that fits in only one cell of a
            # row/column must go there.
            if all(m & (m - 1) == 0 for m in dom):
                return True
            changed = False
            for unit in units:
                once = 0
                twice = 0
                for i in unit:
                    m = dom[i]
                    twice |= once & m
                    once |= m
                if once != full:
                    return False
                singles = once & ~twice
                if singles:
                    for i in unit:
                        inter = dom[i] & singles
                        if inter and inter != dom[i]:
                            if inter & (inter - 1):
                                return False
                            dom[i] = inter
                            changed = True
                            if not inq >> i & 1:
                                inq |= 1 << i
                                stack.append(i)
            if not changed:
                return True

    def search(dom):
        # Branch on the unfilled cell with fewest candidates (MRV),
        # inequality degree breaking ties.
        best = -1
        best_pop = 99
        best_deg = -1
        for i in range(nn):
            p = POP[dom[i]]
            if p > 1 and (p < best_pop
                          or (p == best_pop and degree[i] > best_deg)):
                best = i
                best_pop = p
                best_deg = degree[i]
        if best < 0:
            return dom
        # Least-constraining value first: the value fewest peer cells
        # can still take. Binary branching: assign it, else remove it.
        peer_dom = [dom[q] for q in peers[best]]
        bit = 0
        best_score = 99
        m = dom[best]
        while m:
            b = m & -m
            m ^= b
            s = 0
            for pm in peer_dom:
                if pm & b:
                    s += 1
            if s < best_score:
                best_score = s
                bit = b
        child = dom[:]
        child[best] = bit
        if propagate(child, (best,)):
            got = search(child)
            if got is not None:
                return got
        child = dom[:]
        child[best] &= ~bit
        if child[best] and propagate(child, (best,)):
            return search(child)
        return None

    if not propagate(dom0, range(nn)):
        return [0] * nn
    solved = search(dom0)
    return [MINV[m] for m in solved]


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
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
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        grid = solve(n, givens, ineq)
        for r in range(n):
            out.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for fn in sorted(os.listdir(in_dir)):
            if fn.endswith(".in"):
                name = fn
                break
    except OSError:
        name = None
    if name is None:
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(run(data))
        return
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    result = run(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
