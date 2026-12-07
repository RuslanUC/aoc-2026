from abc import ABC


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


class RelativePosition(Position):
    __slots__ = ("point", "offset_x", "offset_y",)

    def __init__(self, point: str, offset_x: int, offset_y: int) -> None:
        self.point = point
        self.offset_x = offset_x
        self.offset_y = offset_y


class InBetweenPosition(Position):
    __slots__ = ("point_a", "point_b",)

    def __init__(self, point_a: str, point_b: str) -> None:
        self.point_a = point_a
        self.point_b = point_b


def eval_instructions(instructions: dict[str, Position], point: str) -> tuple[int, int]:
    pos = instructions[point]

    if isinstance(pos, KnownPosition):
        return pos.x, pos.y
    elif isinstance(pos, RelativePosition):
        offset_from_x, offset_from_y = eval_instructions(instructions, pos.point)
        return offset_from_x + pos.offset_x, offset_from_y + pos.offset_y
    elif isinstance(pos, InBetweenPosition):
        point_a_x, point_a_y = eval_instructions(instructions, pos.point_a)
        point_b_x, point_b_y = eval_instructions(instructions, pos.point_b)
        return (point_a_x + point_b_x) // 2, (point_a_y + point_b_y) // 2

    raise RuntimeError


def main() -> None:
    with open("inputs/input-07.txt") as f:
        lines = f.read().splitlines()

    conditions = {}

    for line in lines:
        point, condition = line.split(" is ", maxsplit=1)
        if condition.startswith("at "):
            x_str, y_str = condition[3:].split(",")
            conditions[point] = KnownPosition(int(x_str), int(y_str))
        elif condition.startswith("between "):
            point_a, point_b = condition[8:].split(" and ")
            conditions[point] = InBetweenPosition(point_a, point_b)
        elif " from " in condition:
            offset_coords, offset_point = condition.split(" from ")
            x_str, y_str = offset_coords.split(",")
            conditions[point] = RelativePosition(offset_point, int(x_str), int(y_str))
        else:
            raise RuntimeError

    shovel_x, shovel_y = eval_instructions(conditions, "SHOVEL")
    print(f"Part 1: {shovel_x},{shovel_y}")

    # print(conditions)


if __name__ == "__main__":
    main()
