from collections import deque


def get_min_path(region: list[str], from_i: int, from_j: int, to_i: int, to_j: int) -> int | None:
    queue: deque[tuple[int, int, int]] = deque([(from_i, from_j, 0)])
    visited = set()

    while queue:
        i, j, dist = queue.popleft()
        for di, dj in (
            (-1, 0),
            (1, 0),
            (0, 1),
            (0, -1),
        ):
            ni = i + di
            nj = j + dj
            pos = (ni, nj)
            if ni == to_i and nj == to_j:
                return dist + 1
            if region[ni][nj] != "#" and pos not in visited:
                queue.append((ni, nj, dist + 1))
                visited.add(pos)

    return None


def main() -> None:
    with open("inputs/input-10.txt") as f:
        lines: list[str] = f.read().splitlines()

    regions = [[]]
    for line in lines:
        if not line.strip():
            regions.append([])
        else:
            regions[-1].append(line)

    total_instructions = 1

    for reg in regions:
        robots = [(i, j) for i, row in enumerate(reg) for j, col in enumerate(row) if col == "@"]
        shelters = [(i, j) for i, row in enumerate(reg) for j, col in enumerate(row) if col == "S"]

        robots_shelters = []

        for ri, rj in robots:
            robots_shelters.append([])
            for sidx, (si, sj) in enumerate(shelters):
                if dist := get_min_path(reg, ri, rj, si, sj):
                    robots_shelters[-1].append((sidx, dist))

        region_instructions = 0
        for robot_shelters in robots_shelters:
            if len(robot_shelters) != 1:
                raise RuntimeError
            region_instructions += robot_shelters[0][1]

        total_instructions *= region_instructions

    print(f"Part 1: {total_instructions}")


if __name__ == "__main__":
    main()
