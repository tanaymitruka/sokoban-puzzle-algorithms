# Tents Puzzle Algorithms

A playable **Tents** puzzle with **User** and **Computer** modes, built to compare five algorithm design techniques on the same NP-complete problem: **Backtracking**, **Branch & Bound**, **Greedy**, **Divide & Conquer**, and **Dynamic Programming**. The search tree and every pruning decision are logged and visualised.

---

## The Puzzle

1. Each tree gets exactly **one tent**, placed orthogonally adjacent to it (up, down, left, or right).
2. Tents **never touch each other**, not even diagonally.
3. Row and column clues give the exact **number of tents** in that line.

> **Note:** Tents is NP-complete, so every exact approach is exponential in the worst case. This project analyses how each algorithm design technique behaves in practice.

---

## Game Modes

### 1. User Mode
- Click a cell to place or remove a tent, with live rule checking.
- Includes **Check**, **Hint**, and **New Puzzle** controls.

### 2. Computer Mode
- Choose an algorithm and watch it solve step by step.
- Inspect the live **pruning log** and **search tree visualisation**.

---

## Algorithms Implemented

| # | Technique | Notes |
|---|-----------|-------|
| 1 | **Backtracking** | Exhaustive search with constraint checking |
| 2 | **Branch & Bound** | Pruned search using bounding heuristics |
| 3 | **Greedy** | Heuristic-driven local choices |
| 4 | **Divide & Conquer** | Problem decomposition into smaller subproblems |
| 5 | **Dynamic Programming** | Original problem (`dp_original.py`) & variant (`dp_variant.py`) |

---

## Project Structure

```text
tents-puzzle-algorithms/
├── README.md
├── main.py                  # entry point, launches the UI
├── game/
│   ├── grid.py              # grid, trees, tents, clues
│   ├── generator.py         # puzzle generator with a guaranteed solution
│   └── validator.py         # rule checking
├── algorithms/
│   ├── common.py            # SearchStats, logging, shared helpers
│   ├── backtracking.py
│   ├── branch_bound.py
│   ├── greedy.py
│   ├── divide_conquer.py
│   ├── dp_original.py       # DP on the original problem
│   └── dp_variant.py        # DP on the variant
├── ui/
│   ├── user_mode.py
│   ├── cpu_mode.py
│   └── tree_view.py         # search tree and pruning visualisation
├── benchmarks/
│   └── compare.py           # outputs the tables and plots of all algorithms
├── docs/
│   └── analysis.md          # complexity analysis and findings
└── tests/
```