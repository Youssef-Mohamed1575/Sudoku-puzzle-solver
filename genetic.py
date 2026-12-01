import random
import time

from backtracking import get_box_dimensions, is_initial_board_valid, print_board, valid



DEFAULT_PARAMS = {
    "population_size": 300,      
    "max_generations": 3000,     
    "elite_size": 10,            
    "tournament_size": 5,       
    "crossover_rate": 0.9,       
    "mutation_rate": 0.15,       
    "stagnation_limit": 80,      
    "restart_keep_ratio": 0.0,   
    "smart_init": True,          
    "seed": None,                
}



# Free (empty) cell positions of each row, and the digits missing from each row
def analyse_puzzle(board: list[list[int]]) -> tuple[list[list[int]], list[list[int]]]:
    size = len(board)
    free_cols = []
    missing = []
    for r in range(size):
        free_cols.append([c for c in range(size) if board[r][c] == 0])
        present = {v for v in board[r] if v != 0}
        missing.append([d for d in range(1, size + 1) if d not in present])
    return free_cols, missing


# Digits that are already fixed (given) in each column and each box.
# Used to make the initial population smarter than pure random.
def build_given_sets(board: list[list[int]]) -> tuple[list[set[int]], list[set[int]]]:
    size = len(board)
    box_rows, box_cols = get_box_dimensions(size)
    col_given = [set() for _ in range(size)]
    box_given = [set() for _ in range(size)]
    boxes_per_row = size // box_cols
    for r in range(size):
        for c in range(size):
            v = board[r][c]
            if v != 0:
                col_given[c].add(v)
                box_given[(r // box_rows) * boxes_per_row + (c // box_cols)].add(v)
    return col_given, box_given


def random_chromosome(
    board: list[list[int]],
    free_cols: list[list[int]],
    missing: list[list[int]],
    rng: random.Random,
    given_sets: tuple[list[set[int]], list[set[int]]] | None = None,
) -> list[list[int]]:
    size = len(board)
    box_rows, box_cols = get_box_dimensions(size)
    boxes_per_row = size // box_cols
    chrom = [row[:] for row in board]

    for r, cols in enumerate(free_cols):
        digits = missing[r][:]
        rng.shuffle(digits)

        if given_sets is None:
            for c, d in zip(cols, digits):
                chrom[r][c] = d
            continue

        col_given, box_given = given_sets
        cols = cols[:]
        rng.shuffle(cols)
        remaining = digits
        for c in cols:
            b = (r // box_rows) * boxes_per_row + (c // box_cols)
            ok = [d for d in remaining if d not in col_given[c] and d not in box_given[b]]
            d = rng.choice(ok) if ok else rng.choice(remaining)
            remaining.remove(d)
            chrom[r][c] = d

    return chrom


def build_boxes(size: int) -> list[list[tuple[int, int]]]:
    box_rows, box_cols = get_box_dimensions(size)
    boxes = []
    for br in range(0, size, box_rows):
        for bc in range(0, size, box_cols):
            boxes.append([(br + i, bc + j) for i in range(box_rows) for j in range(box_cols)])
    return boxes



def count_conflicts(chrom: list[list[int]], boxes: list[list[tuple[int, int]]]) -> int:
    size = len(chrom)
    total = 0
    for c in range(size):
        total += size - len({chrom[r][c] for r in range(size)})
    for cells in boxes:
        total += size - len({chrom[r][c] for r, c in cells})
    return total


def fitness_from_conflicts(conflicts: int, size: int) -> int:
    max_conflicts = 2 * size * (size - 1)   
    return max_conflicts - conflicts


def conflict_cells(chrom: list[list[int]]) -> set[tuple[int, int]]:
    size = len(chrom)
    boxes = build_boxes(size)
    bad = set()
    for c in range(size):
        seen: dict[int, list[int]] = {}
        for r in range(size):
            seen.setdefault(chrom[r][c], []).append(r)
        for rows in seen.values():
            if len(rows) > 1:
                bad.update((r, c) for r in rows)
    for cells in boxes:
        seen2: dict[int, list[tuple[int, int]]] = {}
        for pos in cells:
            seen2.setdefault(chrom[pos[0]][pos[1]], []).append(pos)
        for group in seen2.values():
            if len(group) > 1:
                bad.update(group)
    return bad



def tournament_select(scored: list[tuple[int, list[list[int]]]], k: int, rng: random.Random):
    best = None
    for _ in range(k):
        cand = scored[rng.randrange(len(scored))]
        if best is None or cand[0] < best[0]:
            best = cand
    return best[1]



def crossover(a: list[list[int]], b: list[list[int]], rng: random.Random) -> list[list[int]]:
    return [(a[r] if rng.random() < 0.5 else b[r])[:] for r in range(len(a))]



def mutate(
    chrom: list[list[int]],
    free_cols: list[list[int]],
    mutation_rate: float,
    rng: random.Random,
) -> None:
    for r, cols in enumerate(free_cols):
        if len(cols) >= 2 and rng.random() < mutation_rate:
            c1, c2 = rng.sample(cols, 2)
            chrom[r][c1], chrom[r][c2] = chrom[r][c2], chrom[r][c1]



def _evolve(
    board: list[list[int]],
    params: dict,
    show_steps: bool,
    stats: dict,
    steps_log: list[dict] | None,
    local_search=None,
) -> list[list[int]]:
    size = len(board)
    rng = random.Random(params["seed"])
    boxes = build_boxes(size)
    free_cols, missing = analyse_puzzle(board)
    given_sets = build_given_sets(board) if params["smart_init"] else None

    pop_size = params["population_size"]
    elite_size = min(params["elite_size"], pop_size)

    def evaluate(chrom):
        stats["evaluations"] += 1
        return count_conflicts(chrom, boxes)

    # Initial population
    population = [random_chromosome(board, free_cols, missing, rng, given_sets) for _ in range(pop_size)]
    scored = sorted(((evaluate(c), c) for c in population), key=lambda x: x[0])

    best_conflicts, best_chrom = scored[0][0], scored[0][1]   # best ever seen (global)
    run_best = best_conflicts                                  # best since the last restart
    last_improve_gen = 0

    for gen in range(params["max_generations"] + 1):
        gen_best, gen_chrom = scored[0]
        avg_conflicts = sum(s[0] for s in scored) / len(scored)

        stats["generations"] = gen
        stats["history_best"].append(gen_best)
        stats["history_avg"].append(round(avg_conflicts, 3))

        if gen_best < best_conflicts:
            best_conflicts, best_chrom = gen_best, gen_chrom
        if gen_best < run_best:
            run_best = gen_best
            last_improve_gen = gen

        if steps_log is not None:
            steps_log.append({
                "generation": gen,
                "action": "generation",
                "best_conflicts": gen_best,
                "avg_conflicts": round(avg_conflicts, 3),
                "fitness": fitness_from_conflicts(gen_best, size),
                "board": [row[:] for row in gen_chrom],
            })

        if show_steps and (gen % 25 == 0 or gen_best == 0):
            print("\n" + "=" * 40)
            print("Generation {}: best conflicts = {}, avg = {:.2f}".format(gen, gen_best, avg_conflicts))
            print_board(gen_chrom)

        # Solved
        if gen_best == 0:
            return gen_chrom

        if gen == params["max_generations"]:
            break

        # Stagnation -> partial restart (keep the best, re-randomise the rest)
        if gen - last_improve_gen >= params["stagnation_limit"]:
            stats["restarts"] += 1
            keep = max(1, int(pop_size * params["restart_keep_ratio"]))
            kept = scored[:keep]
            fresh = [random_chromosome(board, free_cols, missing, rng, given_sets) for _ in range(pop_size - keep)]
            scored = sorted(kept + [(evaluate(c), c) for c in fresh], key=lambda x: x[0])
            last_improve_gen = gen
            run_best = scored[0][0]
            if steps_log is not None:
                steps_log.append({"generation": gen, "action": "restart"})
            if show_steps:
                print("\nRESTART at generation {} (no improvement)".format(gen))
            continue

        # Build next generation: elitism + selection + crossover + mutation
        next_gen = [(s[0], s[1]) for s in scored[:elite_size]]
        while len(next_gen) < pop_size:
            p1 = tournament_select(scored, params["tournament_size"], rng)
            p2 = tournament_select(scored, params["tournament_size"], rng)

            if rng.random() < params["crossover_rate"]:
                child = crossover(p1, p2, rng)
            else:
                child = [row[:] for row in p1]

            mutate(child, free_cols, params["mutation_rate"], rng)

            # Optional hook: a local-search step here turns this GA into a Memetic Algorithm
            if local_search is not None:
                child = local_search(child, board, rng)

            next_gen.append((evaluate(child), child))

        scored = sorted(next_gen, key=lambda x: x[0])

    return best_chrom


def solve_with_details(
    board: list[list[int]],
    show_steps: bool = False,
    record_steps: bool = False,
    local_search=None,
    **overrides,
) -> dict:
    unknown = set(overrides) - set(DEFAULT_PARAMS)
    if unknown:
        raise ValueError(f"Unknown GA parameter(s): {sorted(unknown)}")
    params = {**DEFAULT_PARAMS, **overrides}

    empty_metrics = {
        "generations": 0,
        "evaluations": 0,
        "restarts": 0,
        "best_conflicts": None,
        "elapsed_ms": 0.0,
    }

    if not is_initial_board_valid(board):
        if show_steps:
            print("Invalid board (conflict) -> stop")
        return {"solved": False, "board": board, "steps": [], "metrics": empty_metrics}

    
    if all(v != 0 for row in board for v in row):
        return {"solved": True, "board": board, "steps": [], "metrics": empty_metrics}

    stats = {"generations": 0, "evaluations": 0, "restarts": 0, "history_best": [], "history_avg": []}
    steps_log = [] if record_steps else None

    if show_steps:
        print("Starting Sudoku (Genetic Algorithm):")
        print_board(board)

    start_time = time.perf_counter()
    best = _evolve(board, params, show_steps, stats, steps_log, local_search)
    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 3)

    size = len(board)
    final_conflicts = count_conflicts(best, build_boxes(size))
    
    solved = final_conflicts == 0 and all(
        valid(best, best[r][c], (r, c)) for r in range(size) for c in range(size)
    )

    metrics = {
        "generations": stats["generations"],
        "evaluations": stats["evaluations"],
        "restarts": stats["restarts"],
        "best_conflicts": final_conflicts,
        "elapsed_ms": elapsed_ms,
        "history_best": stats["history_best"],   
        "history_avg": stats["history_avg"],     
    }

    if show_steps:
        print("\n" + "#" * 40)
        print("Solved!" if solved else "No solution found (best attempt shown)")
        print("Generations:", stats["generations"])
        print("Fitness evaluations:", stats["evaluations"])
        print("Restarts:", stats["restarts"])
        print("Remaining conflicts:", final_conflicts)
        print("Elapsed time (ms):", elapsed_ms)
        print_board(best)

    
    if solved:
        for r in range(size):
            board[r][:] = best[r]
        result_board = board
    else:
        result_board = best

    return {
        "solved": solved,
        "board": result_board,
        "steps": steps_log or [],
        "metrics": metrics,
    }



def solve(board: list[list[int]], show_steps: bool = False, **overrides) -> bool:
    return solve_with_details(board, show_steps=show_steps, record_steps=False, **overrides)["solved"]
