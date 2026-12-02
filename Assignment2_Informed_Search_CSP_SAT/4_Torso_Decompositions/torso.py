import heapq
import json
import math
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
RESULT_FILE = HERE / "results.txt"
MAX_W, MAX_POINTS = 501, 20
BUDGET = {"easy": 60, "medium": 120, "hard": 180}          # seconds per graph


def load(name):
    edges = [tuple(map(int, line.split())) for line in open(HERE / "data" / f"{name}.gr") if line.strip()]
    n = max(max(e) for e in edges) + 1
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return n, adj


def widths(perm, adj):
    """w[t] = width of the torso perm[t:] after the elimination (fill-in) process."""
    n = len(perm)
    pos = [0] * n
    for i, v in enumerate(perm):
        pos[v] = i
    out = [{u for u in adj[v] if pos[u] > pos[v]} for v in range(n)]
    deg = [0] * n
    for i, v in enumerate(perm):
        o = out[v]
        deg[i] = len(o)
        if len(o) > 1:              # clique on the out-neighbours = pass them to the earliest one
            m = min(o, key=pos.__getitem__)
            out[m] |= o
            out[m].discard(m)
    w, best = [0] * n, 0
    for t in range(n - 1, -1, -1):
        best = max(best, deg[t])
        w[t] = min(best, MAX_W)
    return w


def min_degree(n, adj, rnd, noise=0.0):
    """Randomised greedy: eliminate the vertex with the smallest (noisy) current degree, random tie-breaking."""
    g, done, perm = [set(a) for a in adj], [False] * n, []
    key = [0.0] * n

    def push(v):
        key[v] = len(g[v]) * (1 + noise * rnd.random())
        heapq.heappush(heap, (key[v], rnd.random(), v))
    heap = []
    for v in range(n):
        push(v)
    while heap:
        k, _, v = heapq.heappop(heap)
        if done[v] or k != key[v]:
            continue
        done[v] = True
        perm.append(v)
        for u in g[v]:
            g[u] |= g[v]
            g[u] -= {u, v}
            push(u)
    return perm


def update(archive, perm, w):
    for t, x in enumerate(w):
        if x < archive[t][0]:
            archive[t] = (x, perm)


def grasp(n, adj, seconds, rnd, archive):
    """Phase 1: many randomised greedy constructions, keep the best width for every threshold t."""
    best, end, runs = None, time.time() + seconds, 0
    while time.time() < end or best is None:
        runs += 1
        perm = min_degree(n, adj, rnd, noise=0.3 * (runs > 1))
        w = widths(perm, adj)
        update(archive, perm, w)
        if best is None or sum(w) < best[0]:
            best = (sum(w), perm)
    return best[1], runs


def simulated_annealing(n, adj, perm, seconds, rnd, archive):
    """Phase 2: SA on the tail of the permutation, where the torso width is decided.
    Move = shift one vertex to another position; cost = sum_t width(t) (= n*501*(1 - hypervolume))."""
    w = widths(perm, adj)
    cost, temp, steps, end = sum(w), 2.0, 0, time.time() + seconds
    lo = max(0, min(next((t for t in range(n) if w[t] < w[0]), n) - 50, n - 400))
    while time.time() < end:
        steps += 1
        cand = perm[:]
        cand.insert(rnd.randrange(lo, n), cand.pop(rnd.randrange(lo, n)))
        cw = widths(cand, adj)
        c = sum(cw)
        if c <= cost or rnd.random() < math.exp((cost - c) / temp):
            perm, cost = cand, c
            update(archive, cand, cw)
        temp = max(temp * 0.999, 0.01)
    return steps


def pareto(archive, n):
    """Non-dominated (t, width) points, then greedy hypervolume selection of at most 20 of them."""
    front, best = [], MAX_W + 1
    for t in range(n):
        if archive[t][0] < best:
            best = archive[t][0]
            front.append((t, best, archive[t][1]))
    while len(front) > MAX_POINTS:                 # drop the point that contributes least hypervolume
        loss = [(front[k + 1][0] - front[k][0]) * (front[k - 1][1] - front[k][1]) for k in range(1, len(front) - 1)]
        front.pop(1 + loss.index(min(loss)))
    return front


def hypervolume(front, n):                         # objectives normalised to [0,1], reference point (1, 1)
    hv = 0
    for k, (t, w, _) in enumerate(front):
        nxt = front[k + 1][0] if k + 1 < len(front) else n
        hv += (nxt - t) / n * (1 - w / MAX_W)
    return hv


if __name__ == "__main__":
    names = sys.argv[1:] or list(BUDGET)
    lines = ["TORSO DECOMPOSITIONS - GRASP + Simulated Annealing"]
    for name in names:
        n, adj = load(name)
        rnd = random.Random(0)
        perm0 = min_degree(n, adj, rnd)
        archive = [(x, perm0) for x in widths(perm0, adj)]
        start_hv = hypervolume(pareto(archive, n), n)
        best, runs = grasp(n, adj, BUDGET[name] / 2, rnd, archive)
        grasp_hv = hypervolume(pareto(archive, n), n)
        steps = simulated_annealing(n, adj, best, BUDGET[name] / 2, rnd, archive)
        front = pareto(archive, n)
        lines.append(f"\n===== {name}: {n} nodes, {sum(map(len, adj)) // 2} edges =====")
        lines.append(f"time: {BUDGET[name]} s, GRASP constructions: {runs}, SA steps: {steps}")
        lines.append(f"Hypervolume  min-degree: {start_hv:.4f}   GRASP: {grasp_hv:.4f}   "
                     f"GRASP + SA: {hypervolume(front, n):.4f}")
        lines.append("Pareto front (torso size, width): " + ", ".join(f"({n - t}, {w})" for t, w, _ in front))
        vectors = [p + [t] for t, _, p in front]
        (HERE / f"submission_{name}.json").write_text(json.dumps(
            [{"decisionVector": vectors, "problem": {"easy": "small-graph", "medium": "medium-graph",
              "hard": "large-graph"}[name], "challenge": "spoc-3-torso-decompositions"}]))
        print("\n".join(lines[-4:]), flush=True)
    RESULT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
