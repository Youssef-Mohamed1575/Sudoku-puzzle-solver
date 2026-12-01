from genetic import print_board, solve, solve_with_details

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

original = [r[:] for r in board]   # solve() fills `board` in place, so keep a pristine copy

print("Current Sudoku:")
print_board(board)

# Same simple call as the backtracking test (returns True / False)
result = solve(board)

if result:
    print("\nSolved Sudoku:")
    print_board(board)
    print("\nSudoku Solved Successfully!")
else:
    print("\nNo Solution Found!")

# Detailed call: metrics and per-generation steps
board_detailed = [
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
details = solve_with_details(board_detailed, record_steps=True)
metrics = {k: v for k, v in details["metrics"].items() if not k.startswith("history")}
print("\nMetrics:", metrics)
print("Recorded steps count:", len(details["steps"]))

# GA parameters can be changed per call, e.g. a bigger population and a fixed seed
tuned = solve_with_details(
    [r[:] for r in original], population_size=500, mutation_rate=0.2, seed=42
)
print("\nTuned run solved:", tuned["solved"], "| generations:", tuned["metrics"]["generations"])
