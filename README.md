# Sudoku Solver (AI310 / CS361 - Project 12)

| File                   | What it is                                                                |
| ---------------------- | ------------------------------------------------------------------------- |
| `backtracking.py`      | Backtracking solver (MRV heuristic)                                       |
| `genetic.py`           | Genetic Algorithm solver (same API as backtracking)                       |
| `test_backtracking.py` | Runs the backtracking solver                                              |
| `test_genetic.py`      | Runs the genetic algorithm solver                                         |
| `memetic.py`           | Memetic Algorithm solver (Genetic Algorithm + Hill Climbing local search) |
| `test_memetic.py`      | Runs the memetic algorithm solver                                         |

## Run in VS Code

1. File > Open Folder... > select this `Sudoku-Solver` folder (so all files sit together).
2. Open `test_genetic.py` (or `test_backtracking.py`) and press the Run button, or in the terminal:
   ```
   python test_genetic.py
   python test_backtracking.py
   python test_memetic.py
   ```
   Requires Python 3.10+ and nothing else (no pip installs).

## GA usage

```python
from genetic import solve, solve_with_details

solve(board)                                   # True / False, solution written into board
res = solve_with_details(board, record_steps=True, seed=42, population_size=500)
res["metrics"]   # generations, evaluations, restarts, best_conflicts, elapsed_ms, history_best, history_avg
```

Tunable parameters: population_size, max_generations, elite_size, tournament_size,
crossover_rate, mutation_rate, stagnation_limit, restart_keep_ratio, smart_init, seed.

## MA usage

```python
from memetic import solve, solve_with_details

solve(board)  # True / False, solution written into board

res = solve_with_details(
    board,
    record_steps=True,
    seed=42,
    population_size=300,
    local_search_iterations=20,
    local_search_neighbors=12
)

res["metrics"]   # generations, evaluations, restarts, best_conflicts,
                 # elapsed_ms, history_best, history_avg,
                 # local_search_calls, local_search_iteration_budget
```

Tunable parameters: Same parameters as GA, plus `local_search_iterations` and `local_search_neighbors`.
