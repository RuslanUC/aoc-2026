import re


def main() -> None:
    with open("inputs/input-11.txt") as f:
        lines: list[str] = f.read().splitlines()

    accumulator = 2026

    def _eval_operand(op: str) -> int:
        if op == "acc":
            return accumulator
        return int(op)

    for line in lines:
        line = line[6:]
        if " if " in line:
            line, condition = line.split(" if ", 1)
            if " > " in condition:
                lhs, rhs = condition.split(" > ", 1)
                if _eval_operand(lhs) <= _eval_operand(rhs):
                    continue
            elif " < " in condition:
                lhs, rhs = condition.split(" < ", 1)
                if _eval_operand(lhs) >= _eval_operand(rhs):
                    continue
            else:
                raise RuntimeError

        lhs, operator, rhs = re.split(r" ([\+\-]) ", line)

        if operator == "+":
            accumulator = _eval_operand(lhs) + _eval_operand(rhs)
        elif operator == "-":
            accumulator = _eval_operand(lhs) - _eval_operand(rhs)
        else:
            raise RuntimeError

    print(f"Part 1: {accumulator}")


if __name__ == "__main__":
    main()
