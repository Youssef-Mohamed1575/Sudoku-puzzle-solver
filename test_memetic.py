from backtracking import print_board
from memetic import solve, solve_with_details

# Example 9x9 Sudoku (same puzzle used in test_genetic.py)
board = [
    [7, 8, 0, 4, 0, 0, 1, 2, 0],
    [6, 0, 0, 0, 7, 5, 0, 0, 9],
    [0, 0, 0, 6, 0, 1, 0, 7, 8],
    [0, 0, 7, 0, 4, 0, 2, 6, 0],
    [0, 0, 1, 0, 5, 0, 9, 3, 0],
    [9, 0, 4, 0, 6, 0, 0, 0, 5],
    [0, 7, 0, 3, 0, 0, 0, 1, 2],
    [1, 2, 0, 0, 0, 7, 4, 0, 0],
    [0, 4, 9, 2, 0, 6, 0, 0, 7],
]

original = [row[:] for row in board]

print("Current Sudoku:")
print_board(board)

# Simple call: returns True / False and fills the board in place if solved.
result = solve(board, seed=42)

if result:
    print("\\nSolved Sudoku:")
    print_board(board)
    print("\\nSudoku Solved Successfully!")
else:
    print("\\nNo Solution Found!")

# Detailed call: metrics and per-generation steps.
board_detailed = [row[:] for row in original]
details = solve_with_details(
    board_detailed,
    record_steps=True,
    seed=42,
)

metrics = {
    key: value
    for key, value in details["metrics"].items()
    if not key.startswith("history")
}
print("\\nMetrics:", metrics)
print("Recorded steps count:", len(details["steps"]))

# Try custom Memetic Algorithm parameters.
tuned = solve_with_details(
    [row[:] for row in original],
    population_size=300,
    mutation_rate=0.2,
    local_search_iterations=30,
    local_search_neighbors=16,
    seed=42,
)

print(
    "\\nTuned run solved:",
    tuned["solved"],
    "| generations:",
    tuned["metrics"]["generations"],
)
