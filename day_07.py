from abc import ABC
from collections import defaultdict


class Position(ABC):
    __slots__ = ()

    def __repr__(self) -> str:
        fields = []
        for cls in self.__class__.mro():
            for slot in getattr(cls, "__slots__", ()):
                fields.append(f"{slot}={getattr(self, slot)!r}")
        return f"{self.__class__.__name__}({', '.join(fields)})"


class KnownPosition(Position):
    __slots__ = ("x", "y",)

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __eq__(self, value: object, /) -> bool:
        return isinstance(value, KnownPosition) and value.x == self.x and value.y == self.y


class RelativePosition(Position):
    __slots__ = ("point", "offset_x", "offset_y",)

    def __init__(self, point: str, offset_x: int, offset_y: int) -> None:
        self.point = point
        self.offset_x = offset_x
        self.offset_y = offset_y

    def __hash__(self) -> int:
        return hash((self.point, self.offset_x, self.offset_y))

    def __eq__(self, value: object, /) -> bool:
        return (
                isinstance(value, RelativePosition)
                and value.point == self.point
                and value.offset_x == self.offset_x
                and value.offset_y == self.offset_y
        )


class InBetweenPosition(Position):
    __slots__ = ("point_a", "point_b",)

    def __init__(self, point_a: str, point_b: str) -> None:
        self.point_a = point_a
        self.point_b = point_b

    def __hash__(self) -> int:
        return hash((self.point_a, self.point_b))

    def __eq__(self, value: object, /) -> bool:
        return isinstance(value, InBetweenPosition) and value.point_a == self.point_a and value.point_b == self.point_b


def eval_instructions(instructions: dict[str, list[Position]], point: str, visited: set[str]) -> tuple[int, int]:
    if point in visited:
        raise RuntimeError

    visited.add(point)
    positions = instructions[point]

    for pos in positions:
        try:
            if isinstance(pos, KnownPosition):
                return pos.x, pos.y
            elif isinstance(pos, RelativePosition):
                offset_from_x, offset_from_y = eval_instructions(instructions, pos.point, visited)
                return offset_from_x + pos.offset_x, offset_from_y + pos.offset_y
            elif isinstance(pos, InBetweenPosition):
                point_a_x, point_a_y = eval_instructions(instructions, pos.point_a, visited)
                point_b_x, point_b_y = eval_instructions(instructions, pos.point_b, visited)
                return (point_a_x + point_b_x) // 2, (point_a_y + point_b_y) // 2
        except RuntimeError:
            ...

    visited.remove(point)

    raise RuntimeError


def main() -> None:
    with open("inputs/input-07.txt") as f:
        lines = f.read().splitlines()

    conditions = defaultdict(list)
    by_condition = defaultdict(set)

    for line in lines:
        point, condition = line.split(" is ", maxsplit=1)
        if condition.startswith("at "):
            x_str, y_str = condition[3:].split(",")
            conditions[point].append(KnownPosition(int(x_str), int(y_str)))
        elif condition.startswith("between "):
            point_a, point_b = condition[8:].split(" and ")
            conditions[point].append(InBetweenPosition(point_a, point_b))
        elif " from " in condition:
            offset_coords, offset_point = condition.split(" from ")
            x_str, y_str = offset_coords.split(",")
            off_x, off_y = int(x_str), int(y_str)
            conditions[offset_point].append(RelativePosition(point, -off_x, -off_y))
            conditions[point].append(RelativePosition(offset_point, off_x, off_y))
            by_condition[line.split(" from")[0] + " from"].add(offset_point)
        else:
            raise RuntimeError
        by_condition[condition].add(point)

    for same_points in by_condition.values():
        if len(same_points) < 2:
            continue
        for point in same_points:
            for point_to_append in same_points:
                if point == point_to_append:
                    continue
                conditions[point].append(RelativePosition(point_to_append, 0, 0))

    # shovel_x, shovel_y = eval_instructions(conditions, "SHOVEL", set())
    # print(f"Part 1: {shovel_x},{shovel_y}")

    barrel_x, barrel_y = eval_instructions(conditions, "X", set())
    print(f"Part 2: {barrel_x},{barrel_y}")


if __name__ == "__main__":
    main()
