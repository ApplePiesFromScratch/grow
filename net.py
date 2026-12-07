"""A network of places and conductances, settled over readings.

A reading is (value; rate). Readings add channel by channel and mix: (a;b)(c;d) = (ac; ad + bc). A ratio is formed
only between two readings, and every division checks its divisor: a still divisor (value 0) is THETA, a named
refusal, never a number.

The network: places joined by conductances. Clamped places (inputs, bias) hold given potentials. Free places settle
where the books close: at each free place, the sum over its edges of g * (v_here - v_there) is 0. The output place
may also be pulled toward a target t through a conductance beta.
"""
from fractions import Fraction as Fr

STRIPS = 2          # 2: mix keeps both strips. 1: the planted fault drops the second.


class Theta(Exception):
    """A named refusal: a ratio whose divisor is still."""


class R:
    __slots__ = ("v", "r")

    def __init__(self, v, r=0):
        self.v, self.r = Fr(v), Fr(r)

    def __add__(self, o):
        o = o if isinstance(o, R) else R(o)
        return R(self.v + o.v, self.r + o.r)

    __radd__ = __add__

    def __neg__(self):
        return R(-self.v, -self.r)

    def __sub__(self, o):
        return self + (-(o if isinstance(o, R) else R(o)))

    def __rsub__(self, o):
        return R(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, R) else R(o)
        if STRIPS == 1:
            return R(self.v * o.v, self.v * o.r)
        return R(self.v * o.v, self.v * o.r + self.r * o.v)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, R) else R(o)
        if o.v == 0:
            raise Theta("divisor still")
        # numerator over denominator, read once: (N'D - ND') / D^2
        return R(self.v / o.v, (self.r * o.v - self.v * o.r) / (o.v * o.v))

    def __repr__(self):
        return f"({self.v}; {self.r})"


def solve(A, b):
    """Gaussian elimination over readings. A pivot is any row whose value in the column is not still; if none, the
    place has nothing to settle against: THETA, named for the column."""
    n = len(b)
    A = [row[:] for row in A]
    b = b[:]
    for c in range(n):
        p = next((i for i in range(c, n) if A[i][c].v != 0), None)
        if p is None:
            raise Theta(f"free place {c} has nothing to settle against")
        A[c], A[p] = A[p], A[c]
        b[c], b[p] = b[p], b[c]
        for i in range(c + 1, n):
            if A[i][c].v == 0 and A[i][c].r == 0:
                continue
            f = A[i][c] / A[c][c]
            for j in range(c, n):
                A[i][j] = A[i][j] - f * A[c][j]
            b[i] = b[i] - f * b[c]
    x = [R(0)] * n
    for i in range(n - 1, -1, -1):
        s = b[i]
        for j in range(i + 1, n):
            s = s - A[i][j] * x[j]
        x[i] = s / A[i][i]
    return x


class Shape:
    """Which places are clamped, which are free, which free place is the output, and the edges."""

    def __init__(self, n_in, n_hidden, bias=(0, 10)):
        self.n_in, self.bias = n_in, list(bias)
        self.clamped = n_in + len(bias)                 # places 0 .. clamped-1
        self.free = n_hidden + 1                         # places clamped .. clamped+free-1; the last is the output
        self.n = self.clamped + self.free
        self.out = self.n - 1
        self.edges = [(a, b) for a in range(self.n) for b in range(a + 1, self.n) if b >= self.clamped]


def settle(shape, G, x, beta=R(0), t=0):
    """Potentials at every place, as readings. G: one reading per edge. x: input potentials."""
    V = [R(v) for v in list(x) + shape.bias]
    k = shape.free
    A = [[R(0) for _ in range(k)] for _ in range(k)]
    b = [R(0) for _ in range(k)]
    for (p, q), g in zip(shape.edges, G):
        for here, there in ((p, q), (q, p)):
            if here < shape.clamped:
                continue
            i = here - shape.clamped
            A[i][i] = A[i][i] + g
            if there < shape.clamped:
                b[i] = b[i] + g * V[there]
            else:
                A[i][there - shape.clamped] = A[i][there - shape.clamped] - g
    o = shape.out - shape.clamped
    A[o][o] = A[o][o] + beta
    b[o] = b[o] + beta * R(t)
    return V + solve(A, b)


def two_cut(shape, G, x, t):
    """One solve with the nudge carried as a reading anchored at 0: beta = (0; 1).
    Returns the free output reading and each edge's signal: half the rate slot of its drop mixed with itself."""
    P = settle(shape, [R(g) for g in G], x, beta=R(0, 1), t=t)
    sig = []
    for (p, q) in shape.edges:
        d = P[p] - P[q]
        sig.append((d * d).r / 2)
    return P[shape.out].v, sig


def adjoint(shape, G, x, t):
    """The textbook gradient of 1/2 (output - t)^2 against each conductance, in plain fractions, by the adjoint
    system: lambda solves A lambda = e_out (output - t); dC/dg_pq = -(lambda_p - lambda_q)(v_p - v_q)."""
    P = settle(shape, [R(g) for g in G], x)
    v = [p.v for p in P]
    k = shape.free
    A = [[R(0) for _ in range(k)] for _ in range(k)]
    for (p, q), g in zip(shape.edges, G):
        for here, there in ((p, q), (q, p)):
            if here < shape.clamped:
                continue
            i = here - shape.clamped
            A[i][i] = A[i][i] + R(g)
            if there >= shape.clamped:
                A[i][there - shape.clamped] = A[i][there - shape.clamped] - R(g)
    e = [R(0)] * k
    e[k - 1] = R(v[shape.out] - t)
    lam = [z.v for z in solve(A, e)]
    L = [Fr(0)] * shape.clamped + lam
    return v[shape.out], [-(L[p] - L[q]) * (v[p] - v[q]) for (p, q) in shape.edges]
