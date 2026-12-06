import math
from collections import defaultdict, deque


def path_from_u_to_v_of_length(graph: dict[int, set[int]], u: int, v: int, length: int) -> tuple[int, ...] | None:
    queue: deque[tuple[int, ...]] = deque([(u,)])
    visited = {u}

    while queue:
        path = queue.popleft()
        for next_light in graph[path[-1]]:
            if next_light in visited:
                continue
            next_path = (*path, next_light)
            if next_light == v and len(path) == length - 1:
                return next_path
            visited.add(next_light)
            queue.append(next_path)

    return None


def fill_grid_sides(grid: list[list[int]], graph: dict[int, set[int]]) -> None:
    side_length = int(math.sqrt(len(graph)))

    corners = list([light for light, connected_to in graph.items() if len(connected_to) == 2])

    top_left = corners.pop(0)
    for i in (0, 1, 2):
        if (path := path_from_u_to_v_of_length(graph, top_left, corners[i], side_length)) is not None:
            for idx, light in enumerate(path):
                grid[0 if grid[0][-1] == -1 else idx][idx if grid[0][-1] == -1 else 0] = light
        if grid[0][-1] > 0 and grid[-1][0] > 0:
            break

    top_right = grid[0][-1]
    corners.remove(top_right)
    bottom_left = grid[-1][0]
    corners.remove(bottom_left)
    bottom_right = corners[0]

    bottom_path = path_from_u_to_v_of_length(graph, bottom_left, bottom_right, side_length)
    if bottom_path is None:
        raise RuntimeError
    for idx, light in enumerate(bottom_path):
        grid[-1][idx] = light

    right_path = path_from_u_to_v_of_length(graph, top_right, bottom_right, side_length)
    if right_path is None:
        raise RuntimeError
    for idx, light in enumerate(right_path):
        grid[idx][-1] = light


def fill_grid_inside(grid: list[list[int]], graph: dict[int, set[int]]) -> None:
    side_length = int(math.sqrt(len(graph)))

    for i in range(1, side_length - 1):
        path = path_from_u_to_v_of_length(graph, grid[i][0], grid[i][-1], side_length)
        if path is None:
            raise RuntimeError
        for idx, light in enumerate(path):
            grid[i][idx] = light


def main() -> None:
    with open("inputs/input-06.txt") as f:
        lines = f.read().splitlines()

    connections_by_num = defaultdict(set)
    for line in lines:
        light, connected_to_str = line.split("-")
        light = int(light)
        for connected_to in map(int, connected_to_str.split(",")):
            connections_by_num[light].add(connected_to)
            connections_by_num[connected_to].add(light)

    side_length = int(math.sqrt(len(connections_by_num)))
    grid: list[list[int]] = [[-1] * side_length for _ in range(side_length)]

    fill_grid_sides(grid, connections_by_num)
    fill_grid_inside(grid, connections_by_num)

    print(f"Part 1: {grid[side_length // 2][side_length // 2]}")


if __name__ == "__main__":
    main()
