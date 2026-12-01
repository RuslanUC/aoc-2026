import heapq
from collections import Counter
from operator import itemgetter


def main() -> None:
    with open("inputs/input-01.txt") as f:
        lines = f.read().splitlines(False)

    counter = Counter(map(int, lines))

    part1_result = 1
    for container_id, _ in counter.most_common(3):
        part1_result *= container_id

    print(f"Part 1: {part1_result}")

    part2_result = 1
    for container_id, _ in heapq.nsmallest(3, counter.items(), key=itemgetter(1)):
        part2_result *= container_id

    print(f"Part 2: {part2_result}")


if __name__ == "__main__":
    main()
