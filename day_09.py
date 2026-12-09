from collections import deque


type Board = list[list[int]]

DIR_LR = 1 << 0  # -
DIR_TB = 1 << 1  # |
DIR_BR = 1 << 2  # F
DIR_BL = 1 << 3  # 7
DIR_TR = 1 << 4  # L
DIR_TL = 1 << 5  # J
DIR_NONE = 1 << 6  # #

ALL_LEFT = DIR_LR | DIR_BL | DIR_TL
ALL_RIGHT = DIR_LR | DIR_BR | DIR_TR
ALL_BOTTOM = DIR_TB | DIR_BR | DIR_BL
ALL_TOP = DIR_TB | DIR_TR | DIR_TL


def has(board: list[list[int]], i: int, j: int, dirs: int) -> bool:
    if i < 0 or i >= len(board) or j < 0 or j >= len(board[0]):
        return False
    return bool(board[i][j] & dirs)


def single_does_not_have(board: list[list[int]], i: int, j: int, dirs: int) -> bool:
    if i < 0 or i >= len(board) or j < 0 or j >= len(board[0]):
        return True
    if board[i][j].bit_count() != 1:
        return True
    return not (board[i][j] & dirs)


CHECKS = {
    # -
    DIR_LR: [
        # should have right on the left
        lambda board, i, j: has(board, i, j - 1, ALL_RIGHT),
        # should have left on the right
        lambda board, i, j: has(board, i, j + 1, ALL_LEFT),
        # should NOT have CONFIRMED bottom on the top
        lambda board, i, j: single_does_not_have(board, i - 1, j, ALL_BOTTOM),
        # should NOT have CONFIRMED top on the bottom
        lambda board, i, j: single_does_not_have(board, i + 1, j, ALL_TOP),
    ],
    # |
    DIR_TB: [
        # should have bottom on the top
        lambda board, i, j: has(board, i - 1, j, ALL_BOTTOM),
        # should have top on the bottom
        lambda board, i, j: has(board, i + 1, j, ALL_TOP),
        # should NOT have CONFIRMED right on the left
        lambda board, i, j: single_does_not_have(board, i, j - 1, ALL_RIGHT),
        # should NOT have CONFIRMED left on the right
        lambda board, i, j: single_does_not_have(board, i, j + 1, ALL_LEFT),
    ],
    # F
    DIR_BR: [
        # should have left on the right
        lambda board, i, j: has(board, i, j + 1, ALL_LEFT),
        # should have top on the bottom
        lambda board, i, j: has(board, i + 1, j, ALL_TOP),
        # should NOT have CONFIRMED right on the left
        lambda board, i, j: single_does_not_have(board, i, j - 1, ALL_RIGHT),
        # should NOT have CONFIRMED bottom on the top
        lambda board, i, j: single_does_not_have(board, i - 1, j, ALL_BOTTOM),
    ],
    # 7
    DIR_BL: [
        # should have right on the left
        lambda board, i, j: has(board, i, j - 1, ALL_RIGHT),
        # should have top on the bottom
        lambda board, i, j: has(board, i + 1, j, ALL_TOP),
        # should NOT have CONFIRMED left on the right
        lambda board, i, j: single_does_not_have(board, i, j + 1, ALL_LEFT),
        # should NOT have CONFIRMED bottom on the top
        lambda board, i, j: single_does_not_have(board, i - 1, j, ALL_BOTTOM),
    ],
    # L
    DIR_TR: [
        # should have left on the right
        lambda board, i, j: has(board, i, j + 1, ALL_LEFT),
        # should have bottom on the top
        lambda board, i, j: has(board, i - 1, j, ALL_BOTTOM),
        # should NOT have CONFIRMED right on the left
        lambda board, i, j: single_does_not_have(board, i, j - 1, ALL_RIGHT),
        # should NOT have CONFIRMED top on the bottom
        lambda board, i, j: single_does_not_have(board, i + 1, j, ALL_TOP),
    ],
    # J
    DIR_TL: [
        # should have right on the left
        lambda board, i, j: has(board, i, j - 1, ALL_RIGHT),
        # should have bottom on the top
        lambda board, i, j: has(board, i - 1, j, ALL_BOTTOM),
        # should NOT have CONFIRMED left on the right
        lambda board, i, j: single_does_not_have(board, i, j + 1, ALL_LEFT),
        # should NOT have CONFIRMED top on the bottom
        lambda board, i, j: single_does_not_have(board, i + 1, j, ALL_TOP),
    ],
}


def check_tile(board: list[list[int]], i: int, j: int) -> bool:
    tile = board[i][j]

    if tile.bit_count() <= 1:
        return False

    for direction, checks in CHECKS.items():
        if (tile & direction) != direction:
            continue
        for check in checks:
            if not check(board, i, j):
                board[i][j] &= ~direction
                break

    return tile != board[i][j]


def fill_possible(board: Board, initial_cells: list[tuple[int, int]] | None = None) -> bool:
    rows = len(board)
    cols = len(board[0])

    if initial_cells is None:
        initial_cells = [(i, j) for i in range(rows) for j in range(cols)]

    to_check: deque[tuple[int, int]] = deque()
    queued = bytearray(rows * cols)

    def enqueue(i: int, j: int) -> None:
        if i < 0 or i >= rows or j < 0 or j >= cols:
            return
        idx = i * cols + j
        if queued[idx]:
            return
        to_check.append((i, j))
        queued[idx] = 1

    for i, j in initial_cells:
        enqueue(i, j)

    changed = False

    while to_check:
        i, j = to_check.popleft()
        queued[i * cols + j] = 0
        if check_tile(board, i, j):
            changed = True
            enqueue(i - 1, j)
            enqueue(i, j - 1)
            enqueue(i + 1, j)
            enqueue(i, j + 1)

    return changed


def check_has_one_loop(board: Board) -> bool:
    start_j = 0
    start_i = 0
    for i in range(len(board)):
        for j in range(len(board[0])):
            if board[i][j] != DIR_NONE:
                start_i = i
                start_j = j
                break
        else:
            continue
        break

    blocked = 0
    for row in board:
        for col in row:
            blocked += col == DIR_NONE

    last_i = last_j = -1
    i = start_i
    j = start_j

    visited = {(i, j)}

    while True:
        new_last_i = i
        new_last_j = j

        if last_i < 0:
            assert board[i][j] == DIR_BR
            last_i = i + 1
            last_j = j

        i_diff = last_i - i

        match board[i][j]:
            case d if d == DIR_BR:
                if i_diff == 1:
                    j += 1
                else:
                    i += 1
            case d if d == DIR_BL:
                if i_diff == 1:
                    j -= 1
                else:
                    i += 1
            case d if d == DIR_TR:
                if i_diff == -1:
                    j += 1
                else:
                    i -= 1
            case d if d == DIR_TL:
                if i_diff == -1:
                    j -= 1
                else:
                    i -= 1
            case d if d == DIR_TB:
                if i_diff == -1:
                    i += 1
                else:
                    i -= 1
            case d if d == DIR_LR:
                if last_j - j == 1:
                    j -= 1
                else:
                    j += 1
            case d if d.bit_count() != 1:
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
    min_bits = 100
    min_pos = 0, 0

    for i, row in enumerate(board):
        for j, col in enumerate(row):
            bits = col.bit_count()
            if bits <= 1:
                continue

            if bits < min_bits:
                min_bits = bits
                min_pos = i, j
                if bits == 2:
                    break
        else:
            continue
        break

    i, j = min_pos

    col = board[i][j]
    for direction in CHECKS:
        if (col & direction) != direction:
            continue

        board_copy = [row.copy() for row in board]
        board_copy[i][j] = direction
        fill_possible(board_copy, [
            (i - 1, j),
            (i, j - 1),
            (i + 1, j),
            (i, j + 1),
        ])

        has_unknown = False
        maybe_solvable = True
        for crow in board_copy:
            for ccol in crow:
                bits = ccol.bit_count()
                if bits != 1 and col != DIR_NONE:
                    has_unknown = True
                    if not bits:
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
    DIR_TB: 2,  # |
    DIR_LR: 3,  # -
    DIR_BR: 5,  # F
    DIR_BL: 7,  # 7
    DIR_TR: 11,  # L
    DIR_TL: 13,  # J
}

DIR_STR = {
    DIR_TB: "|",
    DIR_LR: "-",
    DIR_BR: "F",
    DIR_BL: "7",
    DIR_TR: "L",
    DIR_TL: "J",
    DIR_NONE: "#",
}


def calculate_time(board: Board) -> int:
    need_time = 0
    for i, row in enumerate(board):
        for j, col in enumerate(row):
            if col.bit_count() != 1:
                continue
            need_time += COST.get(col, 0) * (1 + i + j * 1000)
    return need_time


def main() -> None:
    with open("inputs/input-09.txt") as f:
        board_input: list[list[str]] = list(map(list, f.read().splitlines()))

    board = []

    for row in board_input:
        board.append([])
        for col in row:
            match col:
                case "#":
                    board[-1].append(DIR_NONE)
                case ".":
                    board[-1].append(DIR_LR | DIR_TB | DIR_BR | DIR_BL | DIR_TR | DIR_TL)
                case "F":
                    board[-1].append(DIR_BR)
                case "7":
                    board[-1].append(DIR_BL)
                case "L":
                    board[-1].append(DIR_TR)
                case "J":
                    board[-1].append(DIR_TL)
                case "|":
                    board[-1].append(DIR_TB)
                case "-":
                    board[-1].append(DIR_LR)

    fill_possible(board)

    for row in board:
        print("".join((DIR_STR.get(c, ".") for c in row)))

    part1_need_time = calculate_time(board)
    print(f"Part 1: {part1_need_time}")

    solved = solve_part2(board)
    assert solved

    for row in board:
        print("".join((DIR_STR.get(c, ".") for c in row)))

    part2_need_time = calculate_time(solved)
    print(f"Part 2: {part2_need_time}")


if __name__ == "__main__":
    main()
