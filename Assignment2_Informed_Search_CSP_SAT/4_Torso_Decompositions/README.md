# 4. Torso Decompositions – Metaheuristics (GRASP + Simulated Annealing)

## 1. Problem model
([ESA SpOC-3 – Torso Decompositions](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About),
data from [github.com/esa/SpOC3](https://github.com/esa/SpOC3)). Given an undirected graph G with n vertices, a solution
is `x = [p₁, …, pₙ, t]`: a **permutation** of the vertices and a **threshold** t.
* The permutation orients every edge from the earlier to the later vertex.
* Scanning from left to right, the out-neighbours of every vertex are joined into a clique (**fill-in edges**).
* The last `n − t` vertices are the **torso**; its **width** is the maximum out-degree of a torso vertex.

Two objectives: **maximise the torso size** `n − t` and **minimise the width** (capped at 501). Up to 20 vectors are
submitted and scored by the **hypervolume** of their Pareto front.

| Graph | Nodes | Edges |
|---|---|---|
| easy | 1,357 | 2,280 |
| medium | 1,399 | 13,799 |
| hard | 2,426 | 253,895 |

## 2. Representation and evaluation
* **Solution** = permutation; **one permutation gives a whole front**: for every t, `w(t) = max out-degree of perm[t:]`.
* **Fast evaluation** (`widths`): instead of adding all fill-in pairs, the out-set of a vertex is passed to its
  earliest out-neighbour (classic elimination-game trick – it produces exactly the same filled graph);
  ~1 ms for easy, ~0.1 s for hard.
* **Objective of the search:** `cost = Σ_t w(t)`. With objectives normalised to [0,1] and reference point (1,1),
  `HV = 1 − cost / (n · 501)`, so minimising the cost maximises the hypervolume of the permutation's front.
* **Archive:** for every t the best width found by any permutation is kept; at the end the non-dominated points
  are reduced to 20 by repeatedly removing the point with the smallest hypervolume contribution.

## 3. Algorithm (`torso.py`)
1. **Greedy start – minimum degree:** always eliminate the vertex with the smallest current degree
   (the low-degree periphery goes to the front, the dense core forms the torso).
2. **GRASP (½ of the time):** repeat the greedy construction with random tie-breaking and ±30 % noise on the degrees;
   every construction updates the archive.
3. **Simulated Annealing (½ of the time)** on the best permutation: move = take one vertex and insert it at another
   position in the **tail** of the permutation (where the width actually drops); worse moves are accepted with
   probability `exp(−Δ/T)`, geometric cooling `T ← 0.999·T`.
4. Output: `results.txt` and `submission_<graph>.json` (20 decision vectors in the official submission format).

```
python torso.py                 # easy 60 s, medium 120 s, hard 180 s
python torso.py easy            # a single graph
```

## 4. Results

| Graph | GRASP constructions | SA steps | HV min-degree | HV GRASP | HV GRASP + SA | Width of the full graph (t = 0) |
|---|---|---|---|---|---|---|
| easy | 2,349 | 19,114 | 0.9506 | 0.9624 | **0.9629** | 25 → **19** |
| medium | 147 | 6,989 | 0.4928 | 0.5091 | **0.5109** | 281 → **270** |
| hard | 17 | 721 | 0.1010 | 0.1010 | **0.1025** | 499 |

(HV computed as described in section 2; the official score may use another scaling. Pareto fronts are in `results.txt`.)

**Discussion:** the randomised greedy (GRASP) gives the largest improvement because the elimination width is very
sensitive to tie-breaking; SA then improves the tail of the best permutation, e.g. on medium it finds a torso
of 282 vertices with width 263 and lowers the width of the full graph from 281 (min-degree) to 270. On the hard graph
(254k edges) an evaluation is ~100× slower, so only a few hundred SA steps fit in the time budget; a longer budget
would improve it further.
