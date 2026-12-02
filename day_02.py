from typing import Iterable

ORDER = "roygbv" * 2


def measure_distance(instructions: Iterable[str]) -> int:
    last = "r"
    traveled_distance = 0

    for instr in instructions:
        last_idx = ORDER.index(last)
        current_idx = ORDER.index(instr, last_idx + 1)
        traveled_distance += current_idx - last_idx
        last = instr

    return traveled_distance


def main() -> None:
    with open("inputs/input-02.txt") as f:
        programs = f.read().splitlines(False)

    for instructions in programs:
        distance = measure_distance(instructions)
        print(f"Part 1: {distance}")

        maximized = sorted(instructions, key=lambda i: -ORDER.index(i))
        r_count = maximized.count("r")
        if r_count:
            del maximized[-r_count:]
            maximized = ["r"] * r_count + maximized
        maximized_distance = measure_distance(maximized)
        print(f"Part 2: {maximized_distance}")


if __name__ == "__main__":
    main()
