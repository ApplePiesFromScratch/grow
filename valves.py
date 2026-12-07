"""Valves: edges that conduct from p to q only when v_p >= v_q, and are a wall otherwise (a ReLU, as a physical part).

Places are named: inputs i0.., bias b0 (potential 0) and b1 (potential 10), hidden h0.., output o, in that order.
Every edge runs from an earlier place to a later free place. Edges from b0 are plain two-way conductances (the
outlet: without one no current flows). Every other edge is a valve in its direction. A network is a dict
{(p, q): conductance}. Growing adds a hidden place just before o.

Settling: open every valve, solve, set each valve open exactly when its drop is >= 0, solve again; at rest when no
valve changes. Not at rest in 60 solves: THETA ("no settled state").
"""
from fractions import Fraction as Fr
import net
from net import R, Theta, solve

BIAS = {"b0": 0, "b1": 10}
TRIES = 60
FORCE_OPEN = None          # planted fault: an edge held open whatever its drop


def places(n_in, n_hidden):
    return [f"i{k}" for k in range(n_in)] + list(BIAS) + [f"h{k}" for k in range(n_hidden)] + ["o"]


def edges(order):
    clamped = [p for p in order if p[0] in "ib"]
    return [(p, q) for a, p in enumerate(order) for q in order[a + 1:] if q not in clamped]


def hkey(s):
    return Fr(s[1:])


def order_of(G):
    names = set(p for e in G for p in e)
    hid = sorted((p for p in names if p[0] == "h"), key=hkey)
    ins = sorted((p for p in names if p[0] == "i"), key=lambda s: int(s[1:]))
    return ins + list(BIAS) + hid + ["o"]


def _solve(order, G, x, opened, beta, t):
    clamped = [p for p in order if p[0] in "ib"]
    free = [p for p in order if p not in clamped]
    V = {f"i{k}": R(v) for k, v in enumerate(x)}
    V.update({b: R(v) for b, v in BIAS.items()})
    ix = {p: k for k, p in enumerate(free)}
    n = len(free)
    A = [[R(0) for _ in range(n)] for _ in range(n)]
    b = [R(0) for _ in range(n)]
    for (p, q), g in G.items():
        if not opened[(p, q)]:
            continue
        g = g if isinstance(g, R) else R(g)
        for here, there in ((p, q), (q, p)):
            if here in clamped:
                continue
            i = ix[here]
            A[i][i] = A[i][i] + g
            if there in clamped:
                b[i] = b[i] + g * V[there]
            else:
                A[i][ix[there]] = A[i][ix[there]] - g
    o = ix["o"]
    A[o][o] = A[o][o] + beta
    b[o] = b[o] + beta * R(t)
    sol = solve(A, b)
    V.update({p: sol[ix[p]] for p in free})
    return V


def is_valve(e):
    return e[0] != "b0"


def settle(G, x):
    """The free cut: potentials (plain values) and which valves are open."""
    order = order_of(G)
    opened = {e: True for e in G}
    for _ in range(TRIES):
        V = _solve(order, G, x, opened, R(0), 0)
        now = {(p, q): (not is_valve((p, q))) or (V[p].v - V[q].v) >= 0 for (p, q) in G}
        if FORCE_OPEN in now:
            now[FORCE_OPEN] = True
        if now == opened:
            return {p: r.v for p, r in V.items()}, opened
        opened = now
    raise Theta("no settled state")


def two_cut(G, x, t):
    """Valves held as the free cut set them; the nudge carried as beta = (0; 1). Signal = half the rate slot of each
    open valve's drop mixed with itself; a shut valve's is 0. Also counts open valves sitting at a drop of exactly 0."""
    V0, opened = settle(G, x)
    order = order_of(G)
    P = _solve(order, {e: R(g) for e, g in G.items()}, x, opened, R(0, 1), t)
    sig, at_zero = {}, 0
    for (p, q) in G:
        if opened[(p, q)]:
            d = P[p] - P[q]
            sig[(p, q)] = (d * d).r / 2
            at_zero += d.v == 0
        else:
            sig[(p, q)] = Fr(0)
    return V0["o"], sig, at_zero


def adjoint(G, x, t):
    """Textbook gradient with the valves held: the adjoint system on the open valves, in plain fractions."""
    V0, opened = settle(G, x)
    order = order_of(G)
    free = [p for p in order if p[0] not in "ib"]
    ix = {p: k for k, p in enumerate(free)}
    n = len(free)
    A = [[R(0) for _ in range(n)] for _ in range(n)]
    for (p, q), g in G.items():
        if not opened[(p, q)]:
            continue
        for here, there in ((p, q), (q, p)):
            if here not in ix:
                continue
            A[ix[here]][ix[here]] = A[ix[here]][ix[here]] + R(g)
            if there in ix:
                A[ix[here]][ix[there]] = A[ix[here]][ix[there]] - R(g)
    e = [R(0)] * n
    e[ix["o"]] = R(V0["o"] - t)
    lam = {p: z.v for p, z in zip(free, solve(A, e))}
    L = lambda p: lam.get(p, Fr(0))
    return V0["o"], {(p, q): (-(L(p) - L(q)) * (V0[p] - V0[q]) if opened[(p, q)] else Fr(0)) for (p, q) in G}


def books_close(G, x):
    """At every free place what flows in equals what flows out, and every valve is consistent."""
    V, opened = settle(G, x)
    flow = {p: Fr(0) for p in V}
    for (p, q), g in G.items():
        d = V[p] - V[q]
        if opened[(p, q)] and d < 0 and is_valve((p, q)):
            return False
        if not opened[(p, q)] and d > 0:
            return False
        if opened[(p, q)]:
            flow[p] -= g * d
            flow[q] += g * d
    return all(flow[p] == 0 for p in V if p[0] not in "ib")
