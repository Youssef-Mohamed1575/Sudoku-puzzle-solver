"""
Memetic Algorithm (MA) for Sudoku.

This module reuses the Genetic Algorithm implementation and its evolution
pipeline, adding a hill-climbing local-search phase to each generated child.
"""

import random

import genetic


DEFAULT_MEMETIC_PARAMS = {
    **genetic.DEFAULT_PARAMS,
    "local_search_iterations": 20,
    "local_search_neighbors": 12,
}


def hill_climbing(
    chrom: list[list[int]],
    board: list[list[int]],
    rng: random.Random,
    iterations: int = 20,
    neighbors: int = 12,
) -> list[list[int]]:
    """
    Improve one chromosome using hill climbing.

    A chromosome already preserves every row's digits because initialization,
    crossover, and mutation operate on row permutations. Therefore, local
    search swaps two non-given cells in the same row, preserving all clues and
    row constraints while trying to reduce column/box conflicts.

    At each step, sample a neighborhood of swaps and accept the best strict
    improvement. Stop early when no sampled neighbor improves the chromosome.
    """
    size = len(chrom)
    free_cols, _ = genetic.analyse_puzzle(board)
    boxes = genetic.build_boxes(size)

    current = [row[:] for row in chrom]
    current_conflicts = genetic.count_conflicts(current, boxes)

    if current_conflicts == 0:
        return current

    for _ in range(max(0, iterations)):
        best_candidate = None
        best_conflicts = current_conflicts

        # Sample candidate swaps across rows. Only non-fixed cells are changed.
        eligible_rows = [r for r, cols in enumerate(free_cols) if len(cols) >= 2]
        if not eligible_rows:
            break

        for _ in range(max(1, neighbors)):
            r = rng.choice(eligible_rows)
            c1, c2 = rng.sample(free_cols[r], 2)

            candidate = [row[:] for row in current]
            candidate[r][c1], candidate[r][c2] = (
                candidate[r][c2],
                candidate[r][c1],
            )

            candidate_conflicts = genetic.count_conflicts(candidate, boxes)
            if candidate_conflicts < best_conflicts:
                best_candidate = candidate
                best_conflicts = candidate_conflicts
                if best_conflicts == 0:
                    break

        if best_candidate is None:
            # No improving neighbor was found: local optimum for this sample.
            break

        current = best_candidate
        current_conflicts = best_conflicts

        if current_conflicts == 0:
            break

    return current


def solve_with_details(
    board: list[list[int]],
    show_steps: bool = False,
    record_steps: bool = False,
    **overrides,
) -> dict:
    """
    Solve a Sudoku using the Memetic Algorithm.

    GA parameters are accepted with the same names/defaults as genetic.py.
    Additional MA parameters:
      - local_search_iterations: maximum hill-climbing steps per child.
      - local_search_neighbors: candidate swaps examined at each step.

    The returned dictionary has the same structure as genetic.solve_with_details,
    with two additional metrics describing local-search work.
    """
    unknown = set(overrides) - set(DEFAULT_MEMETIC_PARAMS)
    if unknown:
        raise ValueError(f"Unknown Memetic Algorithm parameter(s): {sorted(unknown)}")

    params = {**DEFAULT_MEMETIC_PARAMS, **overrides}
    local_iterations = params.pop("local_search_iterations")
    local_neighbors = params.pop("local_search_neighbors")

    local_stats = {"calls": 0, "steps_limit": 0}

    def local_search(child, original_board, rng):
        local_stats["calls"] += 1
        local_stats["steps_limit"] += max(0, local_iterations)
        return hill_climbing(
            child,
            original_board,
            rng,
            iterations=local_iterations,
            neighbors=local_neighbors,
        )

    result = genetic.solve_with_details(
        board,
        show_steps=show_steps,
        record_steps=record_steps,
        local_search=local_search,
        **params,
    )

    result["metrics"]["local_search_calls"] = local_stats["calls"]
    result["metrics"]["local_search_iteration_budget"] = local_stats["steps_limit"]
    return result


def solve(board: list[list[int]], show_steps: bool = False, **overrides) -> bool:
    """Simple True/False interface, matching genetic.solve()."""
    return solve_with_details(
        board, show_steps=show_steps, record_steps=False, **overrides
    )["solved"]
