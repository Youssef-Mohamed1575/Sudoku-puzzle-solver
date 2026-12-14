from __future__ import annotations

import argparse
import statistics
import time
from collections import defaultdict
from pathlib import Path

import backtracking
import genetic
import memetic


SEEDS = (11, 22, 33)
MAIN_PARAMS = {
    "population_size": 30,
    "max_generations": 100,
    "elite_size": 3,
    "tournament_size": 5,
    "crossover_rate": 0.9,
    "mutation_rate": 0.15,
    "stagnation_limit": 30,
}
MAIN_MA_PARAMS = {**MAIN_PARAMS, "local_search_iterations": 5, "local_search_neighbors": 4}

SWEEP_BASE_PARAMS = {
    "population_size": 30,
    "max_generations": 50,
    "elite_size": 3,
    "tournament_size": 5,
    "crossover_rate": 0.9,
    "mutation_rate": 0.15,
    "stagnation_limit": 20,
}
SWEEP_MA_BASE_PARAMS = {
    **SWEEP_BASE_PARAMS,
    "local_search_iterations": 5,
    "local_search_neighbors": 4,
}

PUZZLES = {
    "Classic preset (30 clues)": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ],
    "Benchmark puzzle (38 clues)": [
        [7, 8, 0, 4, 0, 0, 1, 2, 0],
        [6, 0, 0, 0, 7, 5, 0, 0, 9],
        [0, 0, 0, 6, 0, 1, 0, 7, 8],
        [0, 0, 7, 0, 4, 0, 2, 6, 0],
        [0, 0, 1, 0, 5, 0, 9, 3, 0],
        [9, 0, 4, 0, 6, 0, 0, 0, 5],
        [0, 7, 0, 3, 0, 0, 0, 1, 2],
        [1, 2, 0, 0, 0, 7, 4, 0, 0],
        [0, 4, 9, 2, 0, 6, 0, 0, 7],
    ],
    "Hard preset (24 clues)": [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 3, 0, 8, 5],
        [0, 0, 1, 0, 2, 0, 0, 0, 0],
        [0, 0, 0, 5, 0, 7, 0, 0, 0],
        [0, 0, 4, 0, 0, 0, 1, 0, 0],
        [0, 9, 0, 0, 0, 0, 0, 0, 0],
        [5, 0, 0, 0, 0, 0, 0, 7, 3],
        [0, 0, 2, 0, 1, 0, 0, 0, 0],
        [0, 0, 0, 0, 4, 0, 0, 0, 9],
    ],
}


def clone_board(board: list[list[int]]) -> list[list[int]]:
    return [row[:] for row in board]


def run_one(solver: str, board: list[list[int]], seed: int, params: dict) -> dict:
    work = clone_board(board)
    started = time.perf_counter()
    if solver == "Backtracking":
        result = backtracking.solve_with_details(work, show_steps=False, record_steps=False)
    elif solver == "GA":
        result = genetic.solve_with_details(
            work, show_steps=False, record_steps=False, seed=seed, **params
        )
    elif solver == "MA":
        result = memetic.solve_with_details(
            work, show_steps=False, record_steps=False, seed=seed, **params
        )
    else:
        raise ValueError(f"Unknown solver: {solver}")
    elapsed = time.perf_counter() - started

    metrics = result.get("metrics", {})
    solved = bool(result.get("solved"))
    conflicts = metrics.get("best_conflicts")
    if conflicts is None:
        conflicts = 0 if solved else ""

    return {
        "solved": solved,
        "final_conflicts": conflicts,
        "runtime_seconds": elapsed,
        "generations": metrics.get("generations", 0),
        "evaluations": metrics.get("evaluations", 0),
        "tries": metrics.get("tries", 0),
        "backtracks": metrics.get("backtracks", 0),
        "history_best": list(metrics.get("history_best", [])),
    }


def run_main_comparison(out_dir: Path) -> None:
    print("Running main comparison: 3 puzzles × 3 solvers × 3 seeds")
    histories: dict[tuple[str, str], list[list[int]]] = defaultdict(list)

    for puzzle_name, board in PUZZLES.items():
        for solver in ("Backtracking", "GA", "MA"):
            for seed in SEEDS:
                params = MAIN_PARAMS if solver == "GA" else MAIN_MA_PARAMS
                if solver == "Backtracking":
                    params = {}
                print(f"  {puzzle_name} | {solver} | seed {seed}")
                outcome = run_one(solver, board, seed, params)
                history = outcome.pop("history_best")
                if solver in ("GA", "MA"):
                    histories[(solver, puzzle_name)].append(history)

    max_gen = MAIN_PARAMS["max_generations"]
    for solver in ("GA", "MA"):
        series = {}
        for puzzle_name in PUZZLES:
            run_histories = histories[(solver, puzzle_name)]
            padded = []
            for history in run_histories:
                values = [float(v) for v in history[:max_gen + 1]]
                if values:
                    values.extend([values[-1]] * (max_gen + 1 - len(values)))
                padded.append(values)
            series[puzzle_name] = [
                statistics.fmean(run[g] for run in padded) for g in range(max_gen + 1)
            ]
        write_line_chart_png(out_dir / f"{solver.lower()}_convergence.png", solver, series, max_gen)


def sweep_cases() -> list[tuple[str, str, dict]]:
    cases: list[tuple[str, str, dict]] = []
    for value in (15, 30, 60):
        cases.append(("Population size", str(value), {"population_size": value}))
    for value in (2, 5, 8):
        cases.append(("Tournament size", str(value), {"tournament_size": value}))
    for value in (0.50, 0.90):
        cases.append(("Crossover probability", f"{value:.2f}", {"crossover_rate": value}))
    for value in (0.05, 0.15, 0.30):
        cases.append(("Mutation probability", f"{value:.2f}", {"mutation_rate": value}))
    for value in (1, 3, 6):
        cases.append(("Elite count", str(value), {"elite_size": value}))
    for value in (0, 5, 10):
        cases.append(("MA local-search iterations", str(value), {"local_search_iterations": value}))
    return cases


def run_parameter_sweep(out_dir: Path) -> None:
    puzzle_name = "Benchmark puzzle (38 clues)"
    board = PUZZLES[puzzle_name]
    print("Running parameter sweep on the benchmark puzzle (38 clues; 3 seeds per setting)")
    run_rows: list[dict] = []

    for parameter, value, override in sweep_cases():
        solver = "MA" if parameter == "MA local-search iterations" else "GA"
        base = SWEEP_MA_BASE_PARAMS if solver == "MA" else SWEEP_BASE_PARAMS
        params = {**base, **override}
        for seed in SEEDS:
            print(f"  {solver} | {parameter}={value} | seed {seed}")
            result = run_one(solver, board, seed, params)
            run_rows.append({
                "puzzle": puzzle_name,
                "solver": solver,
                "parameter": parameter,
                "value": value,
                "seed": seed,
                "solved": result["solved"],
                "final_conflicts": result["final_conflicts"],
                "runtime_seconds": result["runtime_seconds"],
                "generations": result["generations"],
                "evaluations": result["evaluations"],
            })

    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in run_rows:
        grouped[(row["parameter"], row["value"])].append(row)

    summary_rows = []
    for parameter, value, _ in sweep_cases():
        rows = grouped[(parameter, value)]
        conflicts = [float(r["final_conflicts"]) for r in rows if r["final_conflicts"] != ""]
        summary_rows.append({
            "parameter": parameter,
            "value": value,
            "solver": rows[0]["solver"],
            "runs": len(rows),
            "solved_runs": sum(bool(r["solved"]) for r in rows),
            "success_rate_percent": round(100 * sum(bool(r["solved"]) for r in rows) / len(rows), 1),
            "mean_final_conflicts": statistics.fmean(conflicts) if conflicts else 0.0,
            "mean_runtime_seconds": statistics.fmean(r["runtime_seconds"] for r in rows),
        })
    write_sweep_png(out_dir / "sweep.png", summary_rows)


def write_sweep_png(path: Path, rows: list[dict]) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("Install Matplotlib to generate the benchmark images.") from exc
    order = [
        "Population size", "Tournament size", "Crossover probability",
        "Mutation probability", "Elite count", "MA local-search iterations",
    ]
    fig, axes = plt.subplots(2, 3, figsize=(15, 8), constrained_layout=True)
    for ax, parameter in zip(axes.flat, order):
        items = [r for r in rows if r["parameter"] == parameter]
        values = [float(r["mean_final_conflicts"] or 0) for r in items]
        labels = [str(r["value"]) for r in items]
        bars = ax.bar(range(len(items)), values, color="#2878b5", width=0.62)
        ax.set_title(parameter, fontsize=11, fontweight="bold")
        ax.set_xticks(range(len(items)), labels)
        ax.set_ylim(0, max(5, max(values, default=0) * 1.2))
        ax.set_ylabel("Mean final conflicts")
        ax.grid(axis="y", color="#d9e1e8", linewidth=0.8)
        ax.set_axisbelow(True)
        for bar, item, value in zip(bars, items, values):
            ax.annotate(f"{value:.2f}\n{item['solved_runs']}/3 solved",
                        (bar.get_x() + bar.get_width()/2, bar.get_height()),
                        xytext=(0, 4), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8)
    fig.suptitle("GA / MA Parameter Sensitivity", fontsize=16, fontweight="bold")
    fig.text(0.5, -0.015,
             "Benchmark Sudoku board; three fixed seeds per setting. Pilot results, lower conflicts are better.",
             ha="center", fontsize=9, color="#526273")
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def write_line_chart_png(path: Path, solver: str, series: dict[str, list[float]], max_gen: int) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("Install Matplotlib to generate the benchmark images.") from exc
    colors = ("#2878b5", "#d47728", "#248a68")
    fig, ax = plt.subplots(figsize=(10, 5.5), constrained_layout=True)
    for (name, values), color in zip(series.items(), colors):
        ax.plot(range(len(values)), values, label=name, color=color, linewidth=2.2)
    ax.set_title(f"{solver} convergence: mean best conflicts", fontsize=15, fontweight="bold")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Mean best conflicts (lower is better)")
    ax.set_xlim(0, max_gen)
    ax.set_xticks(range(0, max_gen + 1, 20))
    ax.grid(color="#d9e1e8", linewidth=0.8)
    ax.legend(frameon=False)
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("all", "main", "sweep"), default="all")
    parser.add_argument("--output-dir", type=Path, default=Path("benchmark_images"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    if args.mode in ("all", "main"):
        run_main_comparison(args.output_dir)
    if args.mode in ("all", "sweep"):
        run_parameter_sweep(args.output_dir)
    print(f"Done. Results saved in: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
