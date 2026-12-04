import itertools
from typing import Iterable

COLORS = "roygbv"


def two_match(s1: Iterable[str], s2: Iterable[str]) -> bool:
    for c1, c2 in zip(s1, s2):
        if c1 == "?" or c2 == "?":
            continue
        if c1 != c2:
            return False
    return True


def string_matches_repeated_pattern(s: str, pattern: list[str] | str) -> bool:
    start = len(pattern)
    for to_check in itertools.batched(s[start:], start):
        if not two_match(to_check, pattern):
            return False
    return True


def calculate_possible_colors(barcode: str, pattern: list[str], unknown: list[int]) -> list[str] | None:
    possible_colors = []

    for idx in unknown:
        possible_colors.append([])

        for color in COLORS:
            pattern[idx] = color
            if string_matches_repeated_pattern(barcode, pattern):
                possible_colors[-1].append(color)

        if not possible_colors[-1]:
            return None

        pattern[idx] = "?"

    recalculate = False

    for i in range(len(unknown) - 1, -1, -1):
        if len(possible_colors[i]) != 1:
            continue
        pattern[unknown[i]] = possible_colors[i][0]
        del unknown[i]
        del possible_colors[i]
        recalculate = True

    if recalculate:
        return calculate_possible_colors(barcode, pattern, unknown)

    return possible_colors


def check_pattern_of_len(barcode: str, pattern: str) -> bool:
    pattern_to_check = list(pattern)
    to_fill = [idx for idx, color in enumerate(pattern_to_check) if color == "?"]

    possible_colors = calculate_possible_colors(barcode, pattern_to_check, to_fill)
    if possible_colors is None:
        return False

    for perm in itertools.product(*possible_colors):
        for idx, color in zip(to_fill, perm):
            pattern_to_check[idx] = color
        matches = string_matches_repeated_pattern(barcode, pattern_to_check)
        if matches:
            return True

    return False


def bruteforce_lol(barcode: str) -> int:
    for i in range(1, len(barcode)):
        pattern = barcode[:i]
        if not string_matches_repeated_pattern(barcode, pattern):
            continue
        if check_pattern_of_len(barcode, pattern):
            return i

    return len(barcode)


def main() -> None:
    with open("inputs/input-04.txt") as f:
        barcodes = f.read().splitlines(False)

    total_instructions = 0

    for barcode in barcodes:
        total_instructions += bruteforce_lol(barcode)

    print(f"Part 1: {total_instructions}")

    barcode = "".join(barcodes)
    part2_instructions = bruteforce_lol(barcode)
    print(f"Part 2: {part2_instructions}")


if __name__ == "__main__":
    main()
