import itertools

PRINT_SQUARES = False


def main() -> None:
    with open("inputs/input-03.txt") as f:
        maps = f.read().split("\n---\n")

    maps = list(map(str.splitlines, maps))
    trees = []

    for map_ in maps:
        trees.append([])
        for i, row in enumerate(map_):
            trees[-1].append([])
            for j, col in enumerate(row):
                if col == "#":
                    trees[-1][-1].append(j)

    squares = []

    for map_idx, map_ in enumerate(trees):
        squares.append(0)
        for i, row in enumerate(map_):
            for left_top, right_top in itertools.combinations(row, 2):
                square_size = right_top - left_top
                next_row_idx = i + square_size
                if next_row_idx >= len(map_):
                    continue
                next_row = map_[next_row_idx]
                if left_top in next_row and right_top in next_row:
                    if PRINT_SQUARES:
                        print(f"square at ({i}, {left_top}): {square_size}x{square_size}")
                    squares[-1] += 1

        map_idx_text = f" (map {map_idx})" if len(trees) > 1 else ""
        print(f"Part 1{map_idx_text}: {squares[-1]}")

        if PRINT_SQUARES:
            print("---")

    for map_idx, map_ in enumerate(trees):
        for i, row in enumerate(map_):
            for left_top in row:
                potential_right_top_corners = []
                for j in range(i + 1, len(map_)):
                    for right_top in map_[j]:
                        # or >= ??
                        if right_top > left_top:
                            potential_right_top_corners.append((j, right_top))

                for p_right_i, p_right_j in potential_right_top_corners:
                    offset_i = p_right_i - i
                    offset_j = p_right_j - left_top
                    bottom_right_i = p_right_i + offset_j
                    bottom_right_j = p_right_j - offset_i
                    if bottom_right_i >= len(map_) or bottom_right_j not in map_[bottom_right_i]:
                        continue
                    bottom_left_i = bottom_right_i - offset_i
                    bottom_left_j = bottom_right_j - offset_j
                    if bottom_left_i >= len(map_) or bottom_left_j not in map_[bottom_left_i]:
                        continue

                    if PRINT_SQUARES:
                        print(f"square at ({i}, {left_top}): offset ({offset_i}, {offset_j})")

                    squares[map_idx] += 1

        map_idx_text = f" (map {map_idx})" if len(trees) > 1 else ""
        print(f"Part 2{map_idx_text}: {squares[map_idx]}")

        if PRINT_SQUARES:
            print("---")


if __name__ == "__main__":
    main()
