"""Exact checks for Sections 2 and 3. The oracles may scan the full input."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from random import Random
from verify import warm, hull, upper, gt, polar, interior, scale, chord

rng = Random(20261224)


def gallop(start, stop, test):
    """First true in [start,stop), or stop."""
    if start == stop or test(start):
        return start
    step = 1
    while start+step < stop and not test(start+step):
        step *= 2
    lo, hi = start+step//2+1, min(stop, start+step)
    while lo < hi:
        mid = (lo+hi)//2
        if test(mid):
            hi = mid
        else:
            lo = mid+1
    return hi


def wrap(groups):
    chains = [upper(g) for g in groups]
    idx = [0]*len(groups)
    p = min((g[0] for g in chains), key=lambda a: (a[0], -a[1]))
    result = [p]
    while True:
        best = None
        for k, g in enumerate(chains):
            i = gallop(idx[k], len(g), lambda j: g[j][0] > p[0])
            if i == len(g):
                idx[k] = i
                continue
            i = gallop(i, len(g)-1, lambda j: gt(p, g[j], g[j+1]) < 0)
            idx[k] = i
            q = g[i]
            for t in g:
                if t[0] > p[0]:
                    assert gt(p, q, t) < 0 or (gt(p, q, t) == 0 and t[0] <= q[0])
            if best is None or gt(p, best, q) > 0 or (gt(p, best, q) == 0 and q[0] > best[0]):
                best = q
        if best is None:
            return result
        result.append(best)
        p = best


for i in range(800):
    g = [hull([(rng.randrange(-8, 9), rng.randrange(-8, 9))
               for _ in range(rng.randrange(3, 32))]) for _ in range(rng.randrange(2, 12))]
    g.append(g[0])
    ref = upper(sum(g, []))
    for b in (1, 2, 4, 16):
        assert wrap([hull(sum(g[j:j+b], [])) for j in range(0, len(g), b)]) == ref
print("3200 grouped galloping wraps with repeated sources passed")


def graph():
    x = [0] + sorted(rng.sample(range(1, 32), rng.randrange(32))) + [32]
    slopes = sorted(rng.choices(range(-8, 9), k=len(x)-1))
    y = [rng.randrange(-120, 121)]
    for a, b, s in zip(x, x[1:], slopes):
        y.append(y[-1] + (b-a)*s)
    return x, y, slopes


def val(g, t):
    x, y, slopes = g
    j = max(0, bisect_left(x, t)-1)
    return y[j] + slopes[j]*(t-x[j])


def prune(gs, lo, hi, tilt=None):
    # Each active list consists of indices a through b-1. The answer
    # stays in [lo,hi]. A bound can be an already discarded knot.
    a = [bisect_right(g[0], lo) for g in gs]
    b = [bisect_left(g[0], hi) for g in gs]
    while all(a[i] < b[i] for i in range(2)):
        mid = [(a[i]+b[i])//2 for i in range(2)]
        xs = [g[0][j] for g, j in zip(gs, mid)]
        u, v = sorted(range(2), key=xs.__getitem__)
        if xs[u] <= lo:
            a[u] = mid[u]+1
            continue
        if xs[v] >= hi:
            b[v] = mid[v]
            continue
        if tilt is None:
            upper_half = sum(g[2][j] for g, j in zip(gs, mid)) >= 0
        else:
            upper_half = sum(g[1][j] for g, j in zip(gs, mid)) + tilt*(xs[1]-xs[0]) <= 0
        if upper_half:
            hi = xs[v]
            b[v] = mid[v]
        else:
            lo = xs[u]
            a[u] = mid[u]+1
    # Scan for test purposes only. The paper uses a final binary search.
    assert any(bisect_right(g[0], lo) >= bisect_left(g[0], hi) for g in gs)
    return lo, hi


def test(gs):
    knots = sorted(set(gs[0][0]+gs[1][0]))
    vals = [sum(val(g, t) for g in gs) for t in knots]
    m = vals.index(min(vals))
    if m not in (0, len(knots)-1):
        lo, hi = prune(gs, 0, 32)
        assert lo <= knots[m] <= hi
    if vals[m] > 0 or vals[0] <= 0:
        return 0
    i = next(j for j, v in enumerate(vals) if v <= 0)
    root = knots[i-1] + F(vals[i-1]*(knots[i]-knots[i-1]), vals[i-1]-vals[i])
    lam = gs[0][2][bisect_left(gs[0][0], knots[m])-1]
    lo, hi = prune(gs, 0, knots[m], lam)
    assert lo < root <= hi
    return 1


def reflect(g):
    return [32-x for x in g[0][::-1]], g[1][::-1], [-s for s in g[2][::-1]]


roots = 0
for _ in range(5000):
    pair = [graph(), graph()]
    roots += test(pair) + test(list(map(reflect, pair)))
print("10000 minimum brackets and endpoint cases passed, including", roots, "root searches")

# h=3,4,5. The two fixed vertices need to be strictly inside the target.
count = 0
for target in [[(4,0),(-3,4),(-3,-4)], [(4,0),(0,4),(-4,0),(0,-4)],
               [(4,0),(1,4),(-4,2),(-4,-2),(1,-4)]]:
    g = target[0]
    a, b = (-1,-1), (-1,1)
    assert all(interior(target, p) for p in (a,b))
    for n in range(len(target), 15):
        anchor = target[1:]
        for j in range(n-len(target)+1):
            t = F(j+1, n-len(target)+2)
            anchor.append(tuple(g[k]+F(1,100)*((1-t)**2*(target[-1][k]-g[k])
                                +t*t*(target[1][k]-g[k])) for k in (0,1)))
        assert len(hull(anchor)) == n and interior(anchor,(0,0))
        for k in range(n-2):
            p = [chord(a,g,F(j+1,n)) if j<k else g if j==k else
                 chord(g,b,F(j+1,n)) for j in range(n-2)] + [b,a]
            mutated = p.copy()
            mutated[k] = scale(g, 1+F(1,10**12))
            for q in (p,mutated):
                assert len(hull(q)) == n and interior(q,(0,0))
                assert set(hull(anchor+q)) == set(target[1:]+[q[k]])
            assert sum(u!=v for u,v in zip(polar(p),polar(mutated))) == 2
            count += 1
print(count, "small-sector and rounded anchor tests passed")
