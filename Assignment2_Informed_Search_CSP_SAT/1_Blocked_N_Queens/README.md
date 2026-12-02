# 1. Blocked N-Queens – A* Search

## 1. Problem model
N queens must be placed on an N×N board in which some cells are **blocked**, so that no two queens attack
each other (same row, column or diagonal) and no queen stands on a blocked cell
([ASP Competition – BlockedQueens](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml)).
Instances are generated randomly (fixed seeds) with 10–25 % blocked cells, N ∈ {8, 16, 24, 32, 64}.

## 2. Search formulation

| Element | Description |
|---|---|
| **State** | Set of placed queens `{(row, col)}` (at most one per row) |
| **Initial state** | Empty board |
| **Action** | Place a queen on a safe cell of the **most constrained empty row** (MRV) |
| **Cost** | Every placed queen costs 1, so `g(s) = k` (queens placed) |
| **Goal test** | `k = N` |
| **A\*** | Priority queue ordered by `f = g + h`, ties broken by larger `g` (deeper node) and then by the tie heuristic |

Since every solution costs exactly N, the true remaining cost of a solvable state is `h*(s) = N − k`,
and `h*(s) = ∞` for a dead end. A good heuristic therefore has to **detect dead ends early** and **order** the nodes well.

## 3. Heuristics

Let `F(r)` be the set of safe columns of an empty row `r` (not attacked, not blocked).

| | Definition | Admissible? |
|---|---|---|
| **h1** – remaining queens | `N − k` | Yes |
| **h2** – forward checking | `N − k`, or `∞` if some empty row has `F(r) = ∅` | Yes (∞ only for real dead ends) |
| **h3** – constrainedness | `Σ_r N / |F(r)|` (∞ if some `F(r) = ∅`) | **No** – every term ≥ 1, it overestimates `N − k` |
| **h4** – *proposed* | `N − k`, or `∞` if the empty rows cannot be assigned **distinct** safe columns (bipartite matching, Kuhn); ties broken by h3 | Yes |

## 4. Results (`python queens.py`, node limit 3,000)

| N | Blocked | h1 | h2 | h3 | h4 |
|---|---|---|---|---|---|
| 8 | 6 | 22 | 17 | 100 | **16** |
| 16 | 38 | 97 | 75 | > 3,000 | **26** |
| 24 | 144 | 109 | 91 | > 3,000 | **26** |
| 32 | 153 | 42 | 38 | > 3,000 | **36** |
| 64 | 409 | 250 | 197 | > 3,000 | **100** |

(numbers = nodes expanded; boards and times are in `results.txt`)

## 5. Discussion and the proposed admissible heuristic
* **h1** is admissible but gives no information: all nodes have `f = N`, so A\* only relies on tie-breaking.
* **h2** prunes dead rows before they are expanded and always expands fewer nodes than h1.
* **h3** measures *how constrained* a state is and is useful to rank children (least-constraining value first),
  but it overestimates the cost, so `f = g + h3` prefers shallow nodes and A\* degenerates towards breadth-first
  search – it never reached a solution for N ≥ 16 within the limit.
* **h4 (proposed)** keeps the good part of each result: the value of h4 is never larger than `N − k`
  (admissible, A\* stays correct), the matching test is a stronger dead-end detector than h2
  (it catches rows that compete for the same few columns), and h3 is used **only as a tie-breaker**,
  where it cannot break admissibility. h4 expands the fewest nodes on every instance (e.g. 100 vs 250 for N = 64).
