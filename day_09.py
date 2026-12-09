from collections import deque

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

BIT_COUNTS = bytes(i.bit_count() for i in range(128))


def has(board: bytearray, cols: int, i: int, j: int, dirs: int) -> bool:
    rows = len(board) // cols
    if i < 0 or i >= rows or j < 0 or j >= cols:
        return False
    return bool(board[i* cols + j] & dirs)


def single_does_not_have(board: bytearray, cols: int, i: int, j: int, dirs: int) -> bool:
    rows = len(board) // cols
    if i < 0 or i >= rows or j < 0 or j >= cols:
        return True
    if BIT_COUNTS[board[i* cols + j]] != 1:
        return True
    return not (board[i* cols + j] & dirs)


CHECKS = {
    # -
    DIR_LR: [
        # should have right on the left
        lambda board, cols, i, j: has(board, cols, i, j - 1, ALL_RIGHT),
        # should have left on the right
        lambda board, cols, i, j: has(board, cols, i, j + 1, ALL_LEFT),
        # should NOT have CONFIRMED bottom on the top
        lambda board, cols, i, j: single_does_not_have(board, cols, i - 1, j, ALL_BOTTOM),
        # should NOT have CONFIRMED top on the bottom
        lambda board, cols, i, j: single_does_not_have(board, cols, i + 1, j, ALL_TOP),
    ],
    # |
    DIR_TB: [
        # should have bottom on the top
        lambda board, cols, i, j: has(board, cols, i - 1, j, ALL_BOTTOM),
        # should have top on the bottom
        lambda board, cols, i, j: has(board, cols, i + 1, j, ALL_TOP),
        # should NOT have CONFIRMED right on the left
        lambda board, cols, i, j: single_does_not_have(board, cols, i, j - 1, ALL_RIGHT),
        # should NOT have CONFIRMED left on the right
        lambda board, cols, i, j: single_does_not_have(board, cols, i, j + 1, ALL_LEFT),
    ],
    # F
    DIR_BR: [
        # should have left on the right
        lambda board, cols, i, j: has(board, cols, i, j + 1, ALL_LEFT),
        # should have top on the bottom
        lambda board, cols, i, j: has(board, cols, i + 1, j, ALL_TOP),
        # should NOT have CONFIRMED right on the left
        lambda board, cols, i, j: single_does_not_have(board, cols, i, j - 1, ALL_RIGHT),
        # should NOT have CONFIRMED bottom on the top
        lambda board, cols, i, j: single_does_not_have(board, cols, i - 1, j, ALL_BOTTOM),
    ],
    # 7
    DIR_BL: [
        # should have right on the left
        lambda board, cols, i, j: has(board, cols, i, j - 1, ALL_RIGHT),
        # should have top on the bottom
        lambda board, cols, i, j: has(board, cols, i + 1, j, ALL_TOP),
        # should NOT have CONFIRMED left on the right
        lambda board, cols, i, j: single_does_not_have(board, cols, i, j + 1, ALL_LEFT),
        # should NOT have CONFIRMED bottom on the top
        lambda board, cols, i, j: single_does_not_have(board, cols, i - 1, j, ALL_BOTTOM),
    ],
    # L
    DIR_TR: [
        # should have left on the right
        lambda board, cols, i, j: has(board, cols, i, j + 1, ALL_LEFT),
        # should have bottom on the top
        lambda board, cols, i, j: has(board, cols, i - 1, j, ALL_BOTTOM),
        # should NOT have CONFIRMED right on the left
        lambda board, cols, i, j: single_does_not_have(board, cols, i, j - 1, ALL_RIGHT),
        # should NOT have CONFIRMED top on the bottom
        lambda board, cols, i, j: single_does_not_have(board, cols, i + 1, j, ALL_TOP),
    ],
    # J
    DIR_TL: [
        # should have right on the left
        lambda board, cols, i, j: has(board, cols, i, j - 1, ALL_RIGHT),
        # should have bottom on the top
        lambda board, cols, i, j: has(board, cols, i - 1, j, ALL_BOTTOM),
        # should NOT have CONFIRMED left on the right
        lambda board, cols, i, j: single_does_not_have(board, cols, i, j + 1, ALL_LEFT),
        # should NOT have CONFIRMED top on the bottom
        lambda board, cols, i, j: single_does_not_have(board, cols, i + 1, j, ALL_TOP),
    ],
}


def check_tile(board: bytearray, cols: int, idx: int) -> bool:
    i, j = divmod(idx, cols)
    tile = board[idx]

    if BIT_COUNTS[tile] <= 1:
        return False

    for direction, checks in CHECKS.items():
        if (tile & direction) != direction:
            continue
        for check in checks:
            if not check(board, cols, i, j):
                board[idx] &= ~direction
                break

    return tile != board[idx]


def fill_possible(
    board: bytearray,
    cols: int,
    initial_cells: list[tuple[int, int]] | None = None,
    unresolved: set[tuple[int, int]] | None = None,
) -> bool:
    rows = len(board) // cols

    if initial_cells is None:
        initial_cells = [(i, j) for i in range(rows) for j in range(cols)]

    to_check: deque[int] = deque()
    queued = bytearray(rows * cols)

    def enqueue(i: int, j: int) -> None:
        if i < 0 or i >= rows or j < 0 or j >= cols:
            return
        idx_ = i * cols + j
        if queued[idx_]:
            return
        to_check.append(idx_)
        queued[idx_] = 1

    for i, j in initial_cells:
        enqueue(i, j)

    changed = False

    while to_check:
        idx = to_check.popleft()
        i, j = divmod(idx, cols)
        queued[idx] = 0

        if check_tile(board, cols, idx):
            changed = True

            if unresolved is not None:
                if BIT_COUNTS[board[idx]] == 1:
                    unresolved.discard((i, j))
                else:
                    unresolved.add((i, j))

            enqueue(i - 1, j)
            enqueue(i, j - 1)
            enqueue(i + 1, j)
            enqueue(i, j + 1)

    return changed


def get_loop_length(board: bytearray, cols: int, start_idx: int, allow_unresolved: bool = True) -> int:
    i, j = divmod(start_idx, cols)

    if board[start_idx] & (DIR_BR | DIR_BL | DIR_TB):
        last_i = i + 1
        last_j = j
    elif board[start_idx] & (DIR_TR | DIR_TL):
        last_i = i - 1
        last_j = j
    elif board[start_idx] & DIR_LR:
        last_i = i
        last_j = j - 1
    else:
        return 0

    visited = bytearray(len(board))
    visited[start_idx] = 1

    while True:
        new_last_i = i
        new_last_j = j

        i_diff = last_i - i

        match board[i * cols + j]:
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
            case d if BIT_COUNTS[d] != 1:
                if BIT_COUNTS[d] == 0 and not allow_unresolved:
                    return 1
                return 0

        last_i = new_last_i
        last_j = new_last_j

        if i * cols + j == start_idx:
            return visited.count(1)

        this_idx = i * cols + j
        if visited[this_idx]:
            return 0

        visited[this_idx] = 1

    return False


def check_has_one_loop(board: bytearray, cols: int) -> bool:
    rows = len(board) // cols
    blocked = board.count(DIR_NONE)

    for i in range(rows):
        for j in range(cols):
            idx = i * cols + j
            if board[idx] != DIR_NONE:
                return get_loop_length(board, cols, idx) == (len(board) - blocked)

    return False


def solve_part2(board: bytearray, cols: int, unresolved: set[tuple[int, int]]) -> bytearray | None:
    min_bits = 7
    min_pos = -1, -1

    for i, j in unresolved:
        col = board[i * cols + j]
        bits = BIT_COUNTS[col]

        if bits == 0:
            return None

        if bits < min_bits:
            min_bits = bits
            min_pos = i, j

    if -1 in min_pos:
        return board if check_has_one_loop(board, cols) else None

    i, j = min_pos
    col = board[i * cols + j]

    for direction in CHECKS:
        if not (col & direction):
            continue

        board_copy = board.copy()
        board_copy[i * cols + j] = direction

        child_unresolved = unresolved.copy()
        child_unresolved.discard(min_pos)

        fill_possible(
            board_copy,
            cols,
            [
                (i - 1, j),
                (i, j - 1),
                (i + 1, j),
                (i, j + 1),
            ],
            child_unresolved,
        )

        solved = solve_part2(board_copy, cols, child_unresolved)

        if solved is not None:
            return solved

    return None


def precalculate_for_part2(board: bytearray, cols: int) -> bytearray:
    for idx, tile in enumerate(board):
        if BIT_COUNTS[tile] < 2:
            continue

        for direction in CHECKS:
            if not (tile & direction):
                continue

            board_copy = board.copy()
            board_copy[idx] = direction

            i, j = divmod(idx, cols)
            fill_possible(
                board_copy,
                cols,
                [
                    (i - 1, j),
                    (i, j - 1),
                    (i + 1, j),
                    (i, j + 1),
                ],
            )

            loop = get_loop_length(board_copy, cols, idx)
            if loop:
                board[idx] &= ~direction

    return board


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


def calculate_time(board: bytearray, cols: int) -> int:
    rows = len(board) // cols

    need_time = 0
    for i in range(rows):
        for j in range(cols):
            col = board[i * cols + j]
            if BIT_COUNTS[col] != 1:
                continue
            need_time += COST.get(col, 0) * (1 + i + j * 1000)
    return need_time


def main() -> None:
    with open("inputs/input-09.txt") as f:
        board_input: list[list[str]] = list(map(list, f.read().splitlines()))

    rows = len(board_input)
    cols = len(board_input[0])

    board = bytearray(rows * cols)

    for i, row in enumerate(board_input):
        for j, col in enumerate(row):
            idx = i * cols + j
            match col:
                case "#":
                    board[idx] = DIR_NONE
                case ".":
                    board[idx] = DIR_LR | DIR_TB | DIR_BR | DIR_BL | DIR_TR | DIR_TL
                case "F":
                    board[idx] = DIR_BR
                case "7":
                    board[idx] = DIR_BL
                case "L":
                    board[idx] = DIR_TR
                case "J":
                    board[idx] = DIR_TL
                case "|":
                    board[idx] = DIR_TB
                case "-":
                    board[idx] = DIR_LR

    fill_possible(board, cols)

    for row in range(rows):
        for col in range(cols):
            print(DIR_STR.get(board[row * cols + col], "."), end="")
        print()

    part1_need_time = calculate_time(board, cols)
    print(f"Part 1: {part1_need_time}")

    print(f"Unknown before precalculation: {sum(1 for tile in board if BIT_COUNTS[tile] >= 2)}")

    # TODO: this loop is ugly workaround because it's 12 AM and im too lazy to fix this now, maybe some time later
    for p in range(3):
        board = precalculate_for_part2(board, cols)
        fill_possible(board, cols)
        print(f"Unknown after precalculation #{p + 1}: {sum(1 for tile in board if BIT_COUNTS[tile] >= 2)}")

    solved = solve_part2(board, cols, {(i, j) for i in range(rows) for j in range(cols) if BIT_COUNTS[board[i * cols + j]] >= 2})
    assert solved

    for row in range(rows):
        for col in range(cols):
            print(DIR_STR.get(solved[row * cols + col], "."), end="")
        print()

    part2_need_time = calculate_time(solved, cols)
    print(f"Part 2: {part2_need_time}")


if __name__ == "__main__":
    main()
