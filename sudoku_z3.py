from z3 import *
import argparse, os, sys

def parse_puzzle(text: str):
    

    if os.path.exists(text):
        with open(text, "r", encoding="utf-8") as f:
            raw = "".join(line.strip() for line in f if line.strip())
    else:
        raw = "".join(text.split())

    if len(raw) != 81:
        raise ValueError(f"Puzzle must have exactly 81 cells (got {len(raw)}).")

    grid = []
    for i in range(9):
        row = []
        for j in range(9):
            ch = raw[i*9 + j]
            if ch in ".0":
                row.append(0)
            elif ch.isdigit() and 1 <= int(ch) <= 9:
                row.append(int(ch))
            else:
                raise ValueError(f"Invalid char '{ch}' at ({i},{j}). Use digits 1-9 or . / 0.")
        grid.append(row)
    return grid

def pretty(grid):
    """print a 9x9 grid."""
    lines = []
    for i, row in enumerate(grid):
        if i % 3 == 0:
            lines.append("+-------+-------+-------+")
        line = []
        for j, v in enumerate(row):
            if j % 3 == 0:
                line.append("|")
            line.append("." if v == 0 else str(v))
        line.append("|")
        lines.append(" ".join(line))
    lines.append("+-------+-------+-------+")
    return "\n".join(lines)

def solve_sudoku(puzzle):
    
    
    X = [[Int(f"x_{i}_{j}") for j in range(9)] for i in range(9)]
    s = Solver()

    # 1..9 in every cell
    for i in range(9):
        for j in range(9):
            s.add(And(1 <= X[i][j], X[i][j] <= 9))

    # given digits
    for i in range(9):
        for j in range(9):
            if puzzle[i][j] != 0:
                s.add(X[i][j] == puzzle[i][j])

    # rows distinct
    for i in range(9):
        s.add(Distinct(X[i]))

    # cols distinct
    for j in range(9):
        s.add(Distinct([X[i][j] for i in range(9)]))

    # 3x3 boxes distinct
    for bi in range(0, 9, 3):
        for bj in range(0, 9, 3):
            block = [X[i][j] for i in range(bi, bi+3) for j in range(bj, bj+3)]
            s.add(Distinct(block))

    if s.check() == sat:
        m = s.model()
        sol = [[m.evaluate(X[i][j]).as_long() for j in range(9)] for i in range(9)]
        return sol
    return None

def main():
    parser = argparse.ArgumentParser(description="Sudoku solver using Z3.")
    parser.add_argument(
        "--puzzle",
        help="81-char string or a path to a file with 9 lines of 9 chars (digits . or 0 for blanks).",
        default=None,
    )
    args = parser.parse_args()

    # Example puzzle (0/./blank = empty)
    sample = (
        "530070000"
        "600195000"
        "098000060"
        "800060003"
        "400803001"
        "700020006"
        "060000280"
        "000419005"
        "000080079"
    )

    source = args.puzzle if args.puzzle else sample
    grid = parse_puzzle(source)
    print("Input:")
    print(pretty(grid), "\n")

    sol = solve_sudoku(grid)
    if sol:
        print("Solution:")
        print(pretty(sol))
    else:
        print("No solution found.")

if __name__ == "__main__":
    main()
