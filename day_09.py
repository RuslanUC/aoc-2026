def check_in(tile: str | list[str], allowed: str) -> bool:
    return any(t in allowed for t in tile)


def check_in_s(tile: str | list[str], allowed: str) -> bool:
    if isinstance(tile, str):
        return tile in allowed
    return False


COST = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def main() -> None:
    with open("inputs/input-09.txt") as f:
        board: list[list[str | list[str]]] = list(map(list, f.read().splitlines()))

    board[0][0] = "F"
    board[0][-1] = "7"
    board[-1][0] = "L"
    board[-1][-1] = "J"

    for i, row in enumerate(board):
        row.insert(0, "#")
        row.append("#")
        for j, col in enumerate(row):
            if col != ".":
                continue
            row[j] = ["|", "-", "F", "7", "L", "J"]

    board.insert(0, ["#"] * len(board[0]))
    board.append(["#"] * len(board[0]))

    changed = True
    while changed:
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
                    if tile == "-" and (check_in_s(board[i - 1][j], "|F7") or check_in_s(board[i + 1][j], "|LJ")):
                        not_possible.append(tile)

                    if tile == "|" and (not check_in(board[i - 1][j], "|F7") or not check_in(board[i + 1][j], "|LJ")):
                        not_possible.append(tile)
                    if tile == "|" and (check_in_s(row[j - 1], "-FL") or check_in_s(row[j + 1], "-7J")):
                        not_possible.append(tile)

                    if tile == "F" and (not check_in(row[j + 1], "-7J") or not check_in(board[i + 1][j], "|LJ")):
                        not_possible.append(tile)
                    if tile == "F" and (check_in_s(board[i - 1][j], "|F7") or check_in_s(row[j - 1], "-FL")):
                        not_possible.append(tile)

                    if tile == "7" and (not check_in(row[j - 1], "-FL") or not check_in(board[i + 1][j], "|LJ")):
                        not_possible.append(tile)
                    if tile == "7" and (check_in_s(board[i - 1][j], "|F7") or check_in_s(row[j + 1], "-7J")):
                        not_possible.append(tile)

                    if tile == "L" and (not check_in(row[j + 1], "-7J") or not check_in(board[i - 1][j], "|F7")):
                        not_possible.append(tile)
                    if tile == "L" and (check_in_s(row[j - 1], "-FL") or check_in_s(board[i + 1][j], "|LJ")):
                        not_possible.append(tile)

                    if tile == "J" and (not check_in(row[j - 1], "-FL") or not check_in(board[i - 1][j], "|F7")):
                        not_possible.append(tile)
                    if tile == "J" and (check_in_s(row[j + 1], "-7J") or check_in_s(board[i + 1][j], "|LJ")):
                        not_possible.append(tile)

                changed = changed or len(not_possible) > 0
                for tile in set(not_possible):
                    col.remove(tile)

                if len(col) == 1:
                    row[j] = col[0]

    del board[0]
    del board[-1]
    for row in board:
        del row[0]
        del row[-1]

    for row in board:
        print("".join(((c if isinstance(c, str) else ".") for c in row)))

    need_time = 0

    for i, row in enumerate(board):
        for j, col in enumerate(row):
            if not isinstance(col, str):
                continue
            need_time += COST.get(col, 0) * (1 + i + j * 1000)

    print(f"Part 1: {need_time}")


if __name__ == "__main__":
    main()
