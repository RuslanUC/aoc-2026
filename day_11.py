import re
from collections import deque
from typing import Literal, Callable, cast


TARGET_VALUE = 2026


def _number_or_acc(s: str) -> Literal["acc"] | int:
    if s == "acc":
        return "acc"
    return int(s)


def _eval_operand(acc: int, op: str | int) -> int:
    if op == "acc":
        return acc
    return cast(int, op)


def ranges_intersect(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int] | None:
    lo = max(a[0], b[0])
    hi = min(a[1], b[1])
    if lo > hi:
        return None
    return lo, hi


def ranges_merge(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    ranges.sort()

    result = []

    for start, end in ranges:
        if not result:
            result.append((start, end))
            continue

        last_start, last_end = result[-1]
        if last_start <= start <= last_end or last_end + 1 == start:
            result[-1] = (last_start, max(last_end, end))
        else:
            result.append((start, end))

    return result



class Condition:
    def __init__(self, op: Literal[">", "<"], lhs: str, rhs: str) -> None:
        self.op = op
        self.lhs = _number_or_acc(lhs)
        self.rhs = _number_or_acc(rhs)
        self._check_func: Callable[[int], bool] = self._gt if op == ">" else self._lt

    def _gt(self, acc: int) -> bool:
        return _eval_operand(acc, self.lhs) > _eval_operand(acc, self.rhs)

    def _lt(self, acc: int) -> bool:
        return _eval_operand(acc, self.lhs) < _eval_operand(acc, self.rhs)

    def check(self, acc: int) -> bool:
        return self._check_func(acc)

    @classmethod
    def parse(cls, condition: str) -> Condition:
        lhs, operator, rhs = re.split(r" ([><]) ", condition)
        return Condition(cast(Literal["<", ">"], operator), lhs, rhs)

    def __repr__(self) -> str:
        return f"Condition(\"{self.lhs} {self.op} {self.rhs}\")"

    def get_run_range(self) -> tuple[int, int]:
        if self.op == ">":
            if self.lhs == "acc":
                # acc > rhs
                # then range is [rhs + 1, inf]
                return int(self.rhs) + 1, 2 ** 64
            else:
                # lhs > acc
                # acc < lhs
                # then range is [-inf, lhs - 1]
                return -(2 ** 64), int(self.lhs) - 1
        else:
            if self.lhs == "acc":
                # acc < rhs
                # then range is [-inf, rhs - 1]
                return -(2 ** 64), int(self.rhs) - 1
            else:
                # lhs < acc
                # acc > lhs
                # then range is [lhs + 1, inf]
                return int(self.lhs) + 1, 2 ** 64

    def get_skip_range(self) -> tuple[int, int]:
        if self.op == ">":
            if self.lhs == "acc":
                # acc > rhs
                # then range is [rhs + 1, inf]
                # then skip range is [-inf, rhs]
                return -(2 ** 64), int(self.rhs)
            else:
                # lhs > acc
                # acc < lhs
                # then range is [-inf, lhs - 1]
                # then skip range is [lhs, inf]
                return int(self.lhs), 2 ** 64
        else:
            if self.lhs == "acc":
                # acc < rhs
                # then range is [-inf, rhs - 1]
                # then skip range is [rhs, inf]
                return int(self.rhs), 2 ** 64
            else:
                # lhs < acc
                # acc > lhs
                # then range is [lhs + 1, inf]
                # then skip range is [-inf, lhs]
                return -(2 ** 64), int(self.lhs)

class Instruction:
    def __init__(self, op: Literal["+", "-"], lhs: str, rhs: str, condition: Condition | None) -> None:
        self.op = op
        self.lhs = _number_or_acc(lhs)
        self.rhs = _number_or_acc(rhs)
        self.condition = condition
        self._eval_func: Callable[[int], int] = self._plus if op == "+" else self._minus
        self._eval_rev_func: Callable[[int], int] = self._minus if op == "+" else self._plus

    def _plus(self, acc: int) -> int:
        return _eval_operand(acc, self.lhs) + _eval_operand(acc, self.rhs)

    def _minus(self, acc: int) -> int:
        return _eval_operand(acc, self.lhs) - _eval_operand(acc, self.rhs)

    def eval(self, acc: int) -> int:
        if self.condition is not None and not self.condition.check(acc):
            return acc
        return self._eval_func(acc)

    def eval_reversed(self, ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
        result = []

        for range_ in ranges:
            match (self.lhs, self.op, self.rhs):
                case ("acc", "+", rhs):
                    before = (range_[0] - int(rhs), range_[1] - int(rhs))
                case (lhs, "+", "acc"):
                    before = (range_[0] - int(lhs), range_[1] - int(lhs))
                case ("acc", "-", rhs):
                    before = (range_[0] + int(rhs), range_[1] + int(rhs))
                case (lhs, "-", "acc"):
                    before = (int(lhs) - range_[1], int(lhs) - range_[0])
                case _:
                    raise RuntimeError

            if self.condition is None:
                result.append(before)
                continue

            before_values = []
            if before_range := ranges_intersect(before, self.condition.get_run_range()):
                before_values.append(before_range)
            if acc_range := ranges_intersect(range_, self.condition.get_skip_range()):
                before_values.append(acc_range)
            result.extend(before_values)

        return ranges_merge(result)

    @classmethod
    def parse(cls, instruction: str) -> Instruction:
        instruction = instruction[6:]
        condition = None
        if " if " in instruction:
            instruction, condition_str = instruction.split(" if ", 1)
            condition = Condition.parse(condition_str)

        lhs, operator, rhs = re.split(r" ([+\-]) ", instruction)
        return Instruction(cast(Literal["+", "-"], operator), lhs, rhs, condition)

    def __repr__(self) -> str:
        condition_repr = ""
        if self.condition:
            condition_repr = f", {self.condition!r}"
        return f"Instruction(\"{self.lhs} {self.op} {self.rhs}\"{condition_repr})"


def solve_part1(instructions: list[Instruction]) -> None:
    accumulator = TARGET_VALUE

    for instruction in instructions:
        accumulator = instruction.eval(accumulator)

    print(f"Part 1: {accumulator}")


def solve_part2(instructions: list[Instruction]) -> None:
    instructions.reverse()

    ranges = [(TARGET_VALUE, TARGET_VALUE)]

    for instr in instructions:
        ranges = instr.eval_reversed(ranges)

    total_start_values = 0
    for start, end in ranges:
        total_start_values += end - start + 1

    print(f"Part 2: {total_start_values}")


def main() -> None:
    with open("inputs/input-11.txt") as f:
        lines: list[str] = f.read().splitlines()

    instructions = [
        Instruction.parse(line)
        for line in lines
    ]

    # solve_part1(instructions)
    solve_part2(instructions)


if __name__ == "__main__":
    main()
