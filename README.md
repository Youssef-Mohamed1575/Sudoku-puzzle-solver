# Sudoku Solver (AI310 / CS361 - Project 12)

Sudoku solver project featuring **Backtracking (MRV)**, **Genetic Algorithm**, and **Memetic Algorithm (GA + Hill Climbing local search)** solvers, unit tests, and an interactive **Streamlit** web UI with CSV import and visual step replay.

## Project Files

| File / Folder | What it is |
| :--- | :--- |
| `app.py` | Interactive Streamlit UI with `N×N` board editing, CSV import, solver metrics, and step replay |
| `backtracking.py` | Backtracking solver (MRV heuristic) and subgrid dimension helper |
| `genetic.py` | Genetic Algorithm solver (`solve` and `solve_with_details` API) |
| `memetic.py` | Memetic Algorithm solver (Genetic Algorithm + Hill Climbing local search) |
| `test_backtracking.py` | Runs tests for the backtracking solver |
| `test_genetic.py` | Runs tests for the genetic algorithm solver |
| `test_memetic.py` | Runs tests for the memetic algorithm solver |
| `ex2.csv` | Sample CSV puzzle file for testing import |
| `.streamlit/config.toml` | Streamlit theme configuration |

## Setup & Running

### 1. Run the Streamlit App
Requires Python 3.10+ and `streamlit`:

```bash
pip install streamlit
streamlit run app.py