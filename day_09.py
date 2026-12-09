import copy
from collections import deque


type BoardTile = str | list[str]
type Board = list[list[BoardTile]]


def check_in(tile: BoardTile, allowed: str) -> bool:
    return any(t in allowed for t in tile)


def check_in_s(tile: BoardTile, allowed: str) -> bool:
    if isinstance(tile, str):
        return tile in allowed
    return False


def fill_possible(board: Board) -> bool:
    changed = False

    for i, row in enumerate(board):
        for j, col in enumerate(row):

            if not isinstance(col, list):
                continue
            not_possible = []
            for tile in col:
                if (i == 0 and tile in "|LJ") \
                        or (i == len(board) - 1 and tile in "|F7") \
                        or (j == 0 and tile in "-7J") \
                        or (j == len(row) - 1 and tile in "-FL"):
                    not_possible.append(tile)
                    continue

                if tile == "-" and (not check_in(row[j - 1], "-FL") or not check_in(row[j + 1], "-7J")):
                    not_possible.append(tile)
                if tile == "-" and ((i - 1 >= 0 and check_in_s(board[i - 1][j], "|F7")) or (i + 1 < len(board) and check_in_s(board[i + 1][j], "|LJ"))):
                    not_possible.append(tile)

                if tile == "|" and (not check_in(board[i - 1][j], "|F7") or not check_in(board[i + 1][j], "|LJ")):
                    not_possible.append(tile)
                if tile == "|" and ((j - 1 >= 0 and check_in_s(row[j - 1], "-FL")) or (j + 1 < len(row) and check_in_s(row[j + 1], "-7J"))):
                    not_possible.append(tile)

                if tile == "F" and (not check_in(row[j + 1], "-7J") or not check_in(board[i + 1][j], "|LJ")):
                    not_possible.append(tile)
                if tile == "F" and ((i - 1 >= 0 and check_in_s(board[i - 1][j], "|F7")) or (j - 1 >= 0 and check_in_s(row[j - 1], "-FL"))):
                    not_possible.append(tile)

                if tile == "7" and (not check_in(row[j - 1], "-FL") or not check_in(board[i + 1][j], "|LJ")):
                    not_possible.append(tile)
                if tile == "7" and ((i - 1 >= 0 and check_in_s(board[i - 1][j], "|F7")) or (j + 1 < len(row) and check_in_s(row[j + 1], "-7J"))):
                    not_possible.append(tile)

                if tile == "L" and (not check_in(row[j + 1], "-7J") or not check_in(board[i - 1][j], "|F7")):
                    not_possible.append(tile)
                if tile == "L" and ((j - 1 >= 0 and check_in_s(row[j - 1], "-FL")) or (i + 1 < len(board) and check_in_s(board[i + 1][j], "|LJ"))):
                    not_possible.append(tile)

                if tile == "J" and (not check_in(row[j - 1], "-FL") or not check_in(board[i - 1][j], "|F7")):
                    not_possible.append(tile)
                if tile == "J" and ((j + 1 < len(row) and check_in_s(row[j + 1], "-7J")) or (i + 1 < len(board) and check_in_s(board[i + 1][j], "|LJ"))):
                    not_possible.append(tile)

            changed = changed or len(not_possible) > 0
            for tile in set(not_possible):
                col.remove(tile)

            if len(col) == 1:
                row[j] = col[0]

    return changed


def check_has_one_loop(board: Board) -> bool:
    start_j = 0
    start_i = 0
    for i in range(len(board)):
        for j in range(len(board[0])):
            if board[i][j] != "#":
                start_i = i
                start_j = j
                break
        else:
            continue
        break

    blocked = 0
    for row in board:
        for col in row:
            blocked += col == "#"

    last_i = last_j = -1
    i = start_i
    j = start_j

    visited = {(i, j)}

    while True:
        new_last_i = i
        new_last_j = j

        if last_i < 0:
            assert board[i][j] == "F"
            last_i = i + 1
            last_j = j

        i_diff = last_i - i

        match board[i][j]:
            case "F":
                if i_diff == 1:
                    j += 1
                else:
                    i += 1
            case "7":
                if i_diff == 1:
                    j -= 1
                else:
                    i += 1
            case "L":
                if i_diff == -1:
                    j += 1
                else:
                    i -= 1
            case "J":
                if i_diff == -1:
                    j -= 1
                else:
                    i -= 1
            case "|":
                if i_diff == -1:
                    i += 1
                else:
                    i -= 1
            case "-":
                if last_j - j == 1:
                    j -= 1
                else:
                    j += 1
            case list():
                return False

        last_i = new_last_i
        last_j = new_last_j

        if i == start_i and j == start_j:
            return len(visited) == (len(board) * len(board[0]) - blocked)

        if (i, j) in visited:
            return False

        visited.add((i, j))

    return False


def solve_part2(board: Board) -> Board | None:
    for i, row in enumerate(board):
        for j, col in enumerate(row):
            if isinstance(col, str):
                continue
            for tile in board[i][j]:
                board_copy = copy.deepcopy(board)
                board_copy[i][j] = tile
                while fill_possible(board_copy):
                    ...

                has_unknown = False
                maybe_solvable = True
                for crow in board_copy:
                    for ccol in crow:
                        if isinstance(ccol, list):
                            has_unknown = True
                            if len(ccol) == 0:
                                maybe_solvable = False

                        if has_unknown and not maybe_solvable:
                            break
                    else:
                        continue
                    break

                if not maybe_solvable:
                    continue

                if has_unknown:
                    if solved := solve_part2(board_copy):
                        return solved
                else:
                    if check_has_one_loop(board_copy):
                        return board_copy

    return None


COST = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def calculate_time(board: Board) -> int:
    need_time = 0
    for i, row in enumerate(board):
        for j, col in enumerate(row):
            if not isinstance(col, str):
                continue
            need_time += COST.get(col, 0) * (1 + i + j * 1000)
    return need_time


def main() -> None:
    with open("inputs/input-09-example-02.txt") as f:
        board: list[list[str | list[str]]] = list(map(list, f.read().splitlines()))

    for i, row in enumerate(board):
        for j, col in enumerate(row):
            if col != ".":
                continue
            row[j] = ["|", "-", "F", "7", "L", "J"]

    while fill_possible(board):
        ...

    for row in board:
        print("".join(((c if isinstance(c, str) else ".") for c in row)))

    part1_need_time = calculate_time(board)
    print(f"Part 1: {part1_need_time}")

    solved = solve_part2(board)
    assert solved

    for row in solved:
        print("".join(((c if isinstance(c, str) else ".") for c in row)))


if __name__ == "__main__":
    main()
