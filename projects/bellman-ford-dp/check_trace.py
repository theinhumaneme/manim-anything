"""Trace-correctness check for the bellman-ford-dp example project.

Runs the exact pseudocode from projects/bellman-ford-dp/outline.md (transcribed line for line below) on the exact
graphs and table shown on screen, prints every value the videos and articles show, and asserts them.

    python3 projects/bellman-ford-dp/check_trace.py
"""
from fractions import Fraction
from math import inf, log, isclose

NEG = "NEGATIVE_CYCLE"


def bellman_ford(V, adj, s, trace=None):
    """BellmanFord(G = (V, E), w, s) from the outline. adj[u] = [(v, w), ...] in the order shown."""
    n = len(V)
    prev = {v: inf for v in V}               # prev = D_0
    prev[s] = 0
    if trace is not None:
        trace.append(dict(prev))
    for i in range(1, n + 1):
        cur = dict(prev)                     # the "D_{i-1}(v)" term
        for u in V:
            if prev[u] != inf:
                for (v, w) in adj[u]:
                    if prev[u] + w < cur[v]:
                        cur[v] = prev[u] + w
        # now cur = D_i and prev = D_{i-1}
        if trace is not None:
            trace.append(dict(cur))
        if i == n:
            for v in V:
                if cur[v] < prev[v]:
                    return NEG
            return prev                      # D_{n-1}
        prev = cur


def fmt(x):
    if x == inf:
        return "∞"
    if isinstance(x, float):
        return f"{x:.2f}"
    return str(x)


def show(V, rows):
    print("      " + "  ".join(f"{v:>6}" for v in V))
    for i, r in enumerate(rows):
        print(f"  D{i}  " + "  ".join(f"{fmt(r[v]):>6}" for v in V))


ok = True


def expect(name, got, want):
    global ok
    good = got == want
    ok &= good
    print(f"  [{'OK ' if good else 'BAD'}] {name}: {got!r}" + ("" if good else f" (expected {want!r})"))


# ── Problem 1: the pset's graph ─────────────────────────────────────────────────────────────────────
print("Problem 1: s→a 2, s→b 5, b→a −4, a→b 5, a→t 2")
V = ["s", "a", "b", "t"]
adj = {"s": [("a", 2), ("b", 5)], "a": [("b", 5), ("t", 2)], "b": [("a", -4)], "t": []}
rows = []
res = bellman_ford(V, adj, "s", rows)
show(V, rows)
expect("D0", [rows[0][v] for v in V], [0, inf, inf, inf])
expect("D1", [rows[1][v] for v in V], [0, 2, 5, inf])
expect("D2", [rows[2][v] for v in V], [0, 1, 5, 4])
expect("D3", [rows[3][v] for v in V], [0, 1, 5, 3])
expect("D4", [rows[4][v] for v in V], [0, 1, 5, 3])
expect("result (D3)", res, {"s": 0, "a": 1, "b": 5, "t": 3})

# Hook: Dijkstra (CLRS DIJKSTRA: extract-min, RELAX every out-edge, no re-insertion) gets t wrong
def dijkstra(V, adj, s):
    d = {v: inf for v in V}; d[s] = 0
    Q = set(V); order = []
    while Q:
        u = min(Q, key=lambda x: (d[x], V.index(x)))
        Q.remove(u); order.append((u, d[u]))
        for v, w in adj[u]:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
    return order, d
order, dj = dijkstra(V, adj, "s")
print("  Dijkstra extraction order:", order)
expect("Dijkstra finishes t at", dict(order)["t"], 4)
expect("true d(t)", res["t"], 3)

# Walk s→b→a→t from the problem statement
expect("w(s→b→a→t)", 5 - 4 + 2, 3)

# Part (b): a walk with n = 4 edges repeats a vertex; cut the cycle
walk = ["s", "a", "b", "a", "t"]
W = {("s", "a"): 2, ("s", "b"): 5, ("b", "a"): -4, ("a", "b"): 5, ("a", "t"): 2}
wt = lambda p: sum(W[(p[k], p[k + 1])] for k in range(len(p) - 1))
expect("edges in s→a→b→a→t", len(walk) - 1, 4)
expect("w(s→a→b→a→t)", wt(walk), 5)
# smallest j with v_j = v_i for some i < j
j = next(j for j in range(len(walk)) if walk[j] in walk[:j])
i = walk.index(walk[j])
expect("repeat (i, j)", (i, j), (1, 3))
cyc = walk[i:j + 1]
expect("cycle a→b→a", cyc, ["a", "b", "a"])
expect("w(cycle)", wt(cyc), 1)
short = walk[:i + 1] + walk[j + 1:]
expect("cut walk", short, ["s", "a", "t"])
expect("w(cut walk) = 5 − 1", wt(short), 4)

# Part (c) direction ⇒: with D3 = D4, check D3(v) ≤ D3(u) + w(u,v) on cycle a→b→a and sum it
D3 = rows[3]
expect("D3(b) ≤ D3(a) + w(a,b): 5 ≤ 1 + 5", (D3["b"], D3["a"] + 5, D3["b"] <= D3["a"] + 5), (5, 6, True))
expect("D3(a) ≤ D3(b) + w(b,a): 1 ≤ 5 − 4", (D3["a"], D3["b"] - 4, D3["a"] <= D3["b"] - 4), (1, 1, True))
lhs = D3["b"] + D3["a"]
rhs_d = D3["a"] + D3["b"]
expect("sum: 6 ≤ 6 + 1, so 0 ≤ w(C) = 1", (lhs, rhs_d, 5 + -4), (6, 6, 1))

# ── Problem 1, negative-cycle variant: a→b changed from 5 to 3 (cycle a→b→a = −1) ───────────────────
print("\nProblem 1 variant: a→b = 3 (cycle a→b→a weighs 3 − 4 = −1)")
adj2 = {"s": [("a", 2), ("b", 5)], "a": [("b", 3), ("t", 2)], "b": [("a", -4)], "t": []}
rows2 = []
res2 = bellman_ford(V, adj2, "s", rows2)
show(V, rows2)
expect("D0", [rows2[0][v] for v in V], [0, inf, inf, inf])
expect("D1", [rows2[1][v] for v in V], [0, 2, 5, inf])
expect("D2", [rows2[2][v] for v in V], [0, 1, 5, 4])
expect("D3", [rows2[3][v] for v in V], [0, 1, 4, 3])
expect("D4", [rows2[4][v] for v in V], [0, 0, 4, 3])
expect("drops in round n", [v for v in V if rows2[4][v] < rows2[3][v]], ["a"])
expect("result", res2, NEG)


print("\nALL OK" if ok else "\nSOME CHECKS FAILED")
