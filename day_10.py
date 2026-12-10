import heapq
from collections import deque
from typing import Sequence

NO_PATH = 99999


def make_distance_map(region: list[str], from_i: int, from_j: int) -> list[list[int]]:
    queue: deque[tuple[int, int, int]] = deque([(from_i, from_j, 0)])
    visited = {(from_i, from_j)}

    distances = [[NO_PATH] * len(region[0]) for _ in region]

    while queue:
        i, j, dist = queue.popleft()
        distances[i][j] = min(dist, distances[i][j])
        for di, dj in (
                (-1, 0),
                (1, 0),
                (0, 1),
                (0, -1),
        ):
            ni = i + di
            nj = j + dj
            pos = (ni, nj)
            if region[ni][nj] != "#" and pos not in visited:
                queue.append((ni, nj, dist + 1))
                visited.add(pos)

    return distances


def get_robots_shelters(distances: list[list[list[int]]], robots: Sequence[tuple[int, int]]) -> list[int]:
    robots_shelters: list[int] = [-1] * len(robots)

    for ridx, (ri, rj) in enumerate(robots):
        for sidx, shelter_distances in enumerate(distances):
            shelter_distances = distances[sidx]
            if shelter_distances[ri][rj] != NO_PATH:
                assert robots_shelters[ridx] == -1
                robots_shelters[ridx] = sidx

    return robots_shelters


def get_shelter_distances(
        distances: list[list[list[int]]], robots: Sequence[tuple[int, int]], robots_shelters: list[int],
) -> list[int]:
    return [
        distances[shelter_idx][ri][rj]
        for (ri, rj), shelter_idx in zip(robots, robots_shelters)
    ]


def solve_part1(regions: list[list[str]]) -> None:
    total_instructions = 1

    for reg in regions:
        robots = [(i, j) for i, row in enumerate(reg) for j, col in enumerate(row) if col == "@"]
        shelters = [(i, j) for i, row in enumerate(reg) for j, col in enumerate(row) if col == "S"]
        distances_to_shelters = [make_distance_map(reg, i, j) for i, j in shelters]
        robots_shelters = get_robots_shelters(distances_to_shelters, robots)

        region_instructions = sum(get_shelter_distances(distances_to_shelters, robots, robots_shelters))
        total_instructions *= region_instructions

    print(f"Part 1: {total_instructions}")


def move_robots(region: list[str], robots: tuple[tuple[int, int], ...], di: int, dj: int) -> tuple[tuple[int, int], ...]:
    return tuple(
        (i + di, j + dj) if region[i + di][j + dj] != "#" else (i, j)
        for i, j in robots
    )


def part2_process_region(region: list[str]) -> int:
    rows = len(region)
    cols = len(region[0])

    robots_ij = tuple((i, j) for i, row in enumerate(region) for j, col in enumerate(row) if col == "@")
    shelters = [(i, j) for i, row in enumerate(region) for j, col in enumerate(row) if col == "S"]
    distances_to_shelters = [make_distance_map(region, i, j) for i, j in shelters]
    robots_shelters = get_robots_shelters(distances_to_shelters, robots_ij)
    robots_shelters_pos = tuple(
        shelters[shelter_idx][0] * cols + shelters[shelter_idx][1]
        for shelter_idx in robots_shelters
    )

    robots = tuple(
        i * cols + j
        for i, j in robots_ij
    )

    instructions: dict[tuple[int, ...], int] = {robots: 0}
    priorities: dict[tuple[int, ...], int] = {robots: 0}
    queue: list[tuple[int, tuple[int, ...]]] = [(0, robots)]
    visited: set[tuple[int, ...]] = {robots}

    moves: list[list[int]] = []
    for di, dj in (
            (-1, 0),
            (1, 0),
            (0, 1),
            (0, -1),
    ):
        moves.append([i for i in range(rows * cols)])
        for i in range(rows):
            for j in range(cols):
                ni = i + di
                nj = j + dj
                if region[i][j] == "#" or region[ni][nj] == "#":
                    continue
                moves[-1][i * cols + j] = ni * cols + nj

    while queue:
        _, robots_positions = heapq.heappop(queue)
        del priorities[robots_positions]

        new_instructions = instructions[robots_positions] + 1
        del instructions[robots_positions]

        for destinations in moves:
            new_positions = tuple(destinations[idx] for idx in robots_positions)
            if robots_positions == new_positions or new_positions in visited:
                continue

            if new_positions == robots_shelters_pos:
                print("!!!", new_instructions, "!!!")
                return new_instructions

            if new_positions in priorities:
                queue.remove((priorities[new_positions], new_positions))
                heapq.heapify(queue)

            priority = new_instructions + max(
                distances_to_shelters[shelter_idx][idx // cols][idx % cols]
                for shelter_idx, idx in zip(robots_shelters, new_positions)
            )

            heapq.heappush(queue, (priority, new_positions))
            instructions[new_positions] = new_instructions
            priorities[new_positions] = priority
            visited.add(new_positions)

    raise RuntimeError


def solve_part2(regions: list[list[str]]) -> None:
    total_instructions = 1

    for reg in regions:
        total_instructions *= part2_process_region(reg)

    print(f"Part 2: {total_instructions}")


def main() -> None:
    with open("inputs/input-10.txt") as f:
        lines: list[str] = f.read().splitlines()

    regions = [[]]
    for line in lines:
        if not line.strip():
            regions.append([])
        else:
            regions[-1].append(line)

    # solve_part1(regions)
    solve_part2(regions)


if __name__ == "__main__":
    main()
