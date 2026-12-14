# Sudoku Solver — AI310 / CS361

An educational Sudoku project that compares three solving methods in a Streamlit app: recursive backtracking with the Minimum Remaining Values (MRV) heuristic, a Genetic Algorithm (GA), and a Memetic Algorithm (MA) that adds hill-climbing local search to the GA.

The app supports 4×4, 6×6, and 9×9 boards. Backtracking searches systematically for a solution. GA and MA are stochastic: they can return their best candidate without solving the puzzle if they reach their run limit.

## Features

- Choose a built-in puzzle or enter a board in the interactive grid.
- Import a puzzle from a CSV file.
- Run Backtracking (MRV), GA, or MA.
- View whether the puzzle was solved, solver-specific metrics, and the resulting board.
- Replay backtracking placements and undo steps, or GA/MA generation snapshots.
- Inspect the project report, diagrams, and supplied benchmark figures.

## Requirements

- Python 3.10 or newer
- Streamlit

The solver modules use the Python standard library. The current archive does not include a `requirements.txt` file.

## Run the app

From the project folder, create and activate a virtual environment, then install Streamlit:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install streamlit
```

Start the application:

```powershell
streamlit run app.py
```

Streamlit will print a local address to open in your browser. Stop the app with **Ctrl+C** in the terminal.

## Use the app

1. In the sidebar, choose a preset and one of the three algorithms.
2. Edit the grid if needed. Use `0` for an empty cell.
3. To load your own board, upload a CSV file.
4. Click **Solve Puzzle**.
5. Review the status and metrics. If step recording is enabled, use the replay controls to inspect the search.

The app checks that the board is square, uses a supported size, contains values in range, and has no conflicting initial clues.

### CSV format

Use a square, comma-separated grid with no header row. Supported sizes are 4×4, 6×6, and 9×9. Enter `0`, `.`, or `?` for an empty cell; otherwise enter a digit from `1` to the board size. Use one of these placeholders for every empty cell; do not leave a CSV field blank.

The included `ex2.csv` is an example input.

## The solvers

### Backtracking with MRV

Chooses the empty cell with the fewest legal values, tries candidates recursively, and undoes a choice when it leads to a dead end. For a valid finite board, it is complete: if a solution exists, the search can find it. The app reports tries, backtracks, dead ends, and elapsed time.

### Genetic Algorithm

Each candidate is a completed grid that preserves the clues and each row's digit set. The algorithm minimizes repeated digits in columns and 3×3 boxes using tournament selection, row-wise crossover, within-row swaps, elitism, and restarts. The app reports generations, evaluations, remaining conflicts, and elapsed time.

### Memetic Algorithm

Uses the GA evolution process and applies hill-climbing swaps to offspring. It accepts swaps that reduce conflicts while preserving clues and row validity. The extra search can improve a candidate, but it also adds computation and does not guarantee a solution.

## Included files

| Path | Purpose |
|---|---|
| `app.py` | Streamlit interface, presets, CSV input, solver selection, results, and replay |
| `backtracking.py` | Sudoku validation, MRV selection, and recursive backtracking |
| `genetic.py` | GA representation, fitness, selection, crossover, mutation, and evolution loop |
| `memetic.py` | Hill-climbing local search and MA wrapper |
| `benchmark.py` | Runs the report's main comparison and parameter sweep; writes three PNG charts |
| `ex2.csv` | Example puzzle for CSV import |
| `test_backtracking.py`, `test_genetic.py`, `test_memetic.py` | Example scripts for running the solvers and viewing metrics |
| `benchmark_images/` | Supplied GA convergence, MA convergence, and parameter-sweep PNGs |
| `final diagram/` | Project diagrams and additional figures |
| `Sudoku Puzzle Solver — AI310 _ CS361 Project Report(final draft).pdf` | Project report |

The `test_*.py` files are demonstration scripts, not a formal automated test suite. For example, run one from the project folder with:

```powershell
python test_backtracking.py
```

The GA and MA examples may take longer because they run stochastic searches.

## Regenerate benchmark figures

Place `benchmark.py` in the project folder beside the solver modules, then run:

```powershell
python benchmark.py
```

The script runs the main comparison and the one-factor parameter sweep using three fixed seeds. It writes only three PNG files to `benchmark_images/`: `ga_convergence.png`, `ma_convergence.png`, and `sweep.png`. It does not save CSV or SVG files. Matplotlib is needed to create these images.

The report describes the main comparison across three puzzles and three fixed seeds, plus a one-factor parameter sweep on the 38-clue benchmark puzzle. Since GA and MA use stochastic search and small pilot samples, the results should be read as exploratory rather than as general performance guarantees. Because the script saves images only, it does not preserve the underlying run-level data.
