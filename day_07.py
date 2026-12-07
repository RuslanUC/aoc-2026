import z3


def make_vars(variables: dict[str, tuple[z3.ArithRef, z3.ArithRef]], point: str) -> tuple[z3.ArithRef, z3.ArithRef]:
    if point not in variables:
        point_x, point_y = z3.Reals(f"{point}_x {point}_y")
        variables[point] = point_x, point_y
    return variables[point]


def main() -> None:
    with open("inputs/input-07.txt") as f:
        lines = f.read().splitlines()

    variables: dict[str, tuple[z3.ArithRef, z3.ArithRef]] = {}

    solver = z3.Solver()

    for line in lines:
        point, condition = line.split(" is ", maxsplit=1)
        point_x, point_y = make_vars(variables, point)
        if condition.startswith("at "):
            x_str, y_str = condition[3:].split(",")
            solver.add(point_x == int(x_str))
            solver.add(point_y == int(y_str))
        elif condition.startswith("between "):
            point_a, point_b = condition[8:].split(" and ")
            point_a_x, point_a_y = make_vars(variables, point_a)
            point_b_x, point_b_y = make_vars(variables, point_b)
            solver.add(point_x == (point_a_x + point_b_x) / 2)
            solver.add(point_y == (point_a_y + point_b_y) / 2)
        elif " from " in condition:
            offset_coords, offset_point = condition.split(" from ")
            other_x, other_y = make_vars(variables, offset_point)
            x_str, y_str = offset_coords.split(",")
            solver.add(point_x == other_x + int(x_str))
            solver.add(point_y == other_y + int(y_str))
        else:
            raise RuntimeError

    if solver.check() != z3.sat:
        raise RuntimeError

    model = solver.model()

    shovel_x_var, shovel_y_var = make_vars(variables, "SHOVEL")
    shovel_x = model[shovel_x_var]
    shovel_y = model[shovel_y_var]
    print(f"Part 1: {shovel_x},{shovel_y}")

    barrel_x_var, barrel_y_var = make_vars(variables, "X")
    barrel_x = model[barrel_x_var]
    barrel_y = model[barrel_y_var]
    print(f"Part 2: {barrel_x},{barrel_y}")


if __name__ == "__main__":
    main()
