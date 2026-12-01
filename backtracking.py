import time


# Get subgrid (box) dimensions based on grid size
def get_box_dimensions(size: int) -> tuple[int, int]:
    box_map = {
        4: (2, 2),
        6: (2, 3),
        9: (3, 3),
    }
    if size not in box_map:
        raise ValueError(f"Unsupported grid size: {size}. Expected 4, 6, or 9.")
    return box_map[size]


# Check if a number is valid
def valid(board: list[list[int]], num: int, pos: tuple[int, int]) -> bool:
    size = len(board)
    box_rows, box_cols = get_box_dimensions(size)
    row, col = pos

    for j in range(size):
        if board[row][j] == num and j != col:
            return False

    for i in range(size):
        if board[i][col] == num and i != row:
            return False

    box_row = (row // box_rows) * box_rows
    box_col = (col // box_cols) * box_cols
    for i in range(box_row, box_row + box_rows):
        for j in range(box_col, box_col + box_cols):
            if board[i][j] == num and (i, j) != pos:
                return False

    return True


# Check the initial board
def is_initial_board_valid(board: list[list[int]]) -> bool:
    size = len(board)
    if size not in (4, 6, 9) or any(len(row) != size for row in board):
        return False

    for r in range(size):
        for c in range(size):
            num = board[r][c]
            if type(num) is not int or not (0 <= num <= size):
                return False
            if num != 0 and not valid(board, num, (r, c)):
                return False

    return True


# Find the best empty cell (MRV: cell with fewest valid options)
def find_best_empty(board: list[list[int]]):
    size = len(board)
    best = None
    best_count = size + 1

    for r in range(size):
        for c in range(size):
            if board[r][c] == 0:
                options = [n for n in range(1, size + 1) if valid(board, n, (r, c))]
                if len(options) < best_count:
                    best = (r, c, options)
                    best_count = len(options)
                    if best_count == 0:
                        return best

    return best


# Print the Sudoku board
def print_board(board: list[list[int]]) -> None:
    size = len(board)
    box_rows, box_cols = get_box_dimensions(size)
    horizontal_sep = "-" * (size * 2 + box_cols + 1)

    for i in range(size):
        if i % box_rows == 0 and i != 0:
            print(horizontal_sep)
        row = []
        for j in range(size):
            if j % box_cols == 0 and j != 0:
                row.append("|")
            row.append(str(board[i][j]))
        print(" ".join(row))


# Solve Sudoku using Backtracking (preserves step prints and adds detailed tracking)
def _solve(
    board: list[list[int]],
    show_steps: bool,
    counter: list[int],
    stats: dict,
    steps_log: list[dict] | None,
) -> bool:
    best = find_best_empty(board)
    if best is None:
        return True

    row, col, options = best
    if len(options) == 0:
        stats["dead_ends"] += 1
        if steps_log is not None:
            steps_log.append({
                "step": counter[0],
                "action": "dead_end",
                "row": row,
                "col": col,
                "num": None,
            })
        if show_steps:
            print("\nNo valid number at ({}, {})".format(row + 1, col + 1))
        return False

    for num in options:
        counter[0] += 1
        stats["tries"] = counter[0]
        board[row][col] = num

        if steps_log is not None:
            steps_log.append({
                "step": counter[0],
                "action": "place",
                "row": row,
                "col": col,
                "num": num,
            })

        if show_steps:
            print("\n" + "=" * 40)
            print("Step {}: Place {} at ({}, {})".format(counter[0], num, row + 1, col + 1))
            print_board(board)

        if _solve(board, show_steps, counter, stats, steps_log):
            return True

        stats["backtracks"] += 1
        if steps_log is not None:
            steps_log.append({
                "step": counter[0],
                "action": "backtrack",
                "row": row,
                "col": col,
                "num": 0,
            })

        if show_steps:
            print("\n" + "-" * 40)
            print("BACKTRACK: Remove {} from ({}, {})".format(num, row + 1, col + 1))

        board[row][col] = 0

        if show_steps:
            print_board(board)

    return False


# Start the solving process and return detailed result dictionary
def solve_with_details(
    board: list[list[int]],
    show_steps: bool = False,
    record_steps: bool = False,
) -> dict:
    if not is_initial_board_valid(board):
        if show_steps:
            print("Invalid board (conflict) -> stop")
        return {
            "solved": False,
            "board": board,
            "steps": [],
            "metrics": {
                "tries": 0,
                "backtracks": 0,
                "dead_ends": 0,
                "elapsed_ms": 0.0,
            },
        }

    counter = [0]
    stats = {"tries": 0, "backtracks": 0, "dead_ends": 0}
    steps_log = [] if record_steps else None

    if show_steps:
        print("Starting Sudoku:")
        print_board(board)

    start_time = time.perf_counter()
    result = _solve(board, show_steps, counter, stats, steps_log)
    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 3)

    metrics = {
        "tries": counter[0],
        "backtracks": stats["backtracks"],
        "dead_ends": stats["dead_ends"],
        "elapsed_ms": elapsed_ms,
    }

    if show_steps:
        print("\n" + "#" * 40)
        print("Solved!" if result else "No solution found")
        print("Total tries:", counter[0])
        print("Total backtracks:", stats["backtracks"])
        print("Dead ends:", stats["dead_ends"])
        print("Elapsed time (ms):", elapsed_ms)
        if result:
            print_board(board)

    return {
        "solved": result,
        "board": board,
        "steps": steps_log or [],
        "metrics": metrics,
    }


# Keep backward-compatible bool return while also exposing details via solve_with_details
def solve(board: list[list[int]], show_steps: bool = False) -> bool:
    return solve_with_details(board, show_steps=show_steps, record_steps=False)["solved"]
