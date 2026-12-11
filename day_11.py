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

    def eval_reversed(self, acc: int) -> list[int]:
        match (self.lhs, self.op, self.rhs):
            case ("acc", "+", rhs):
                before = acc - int(rhs)
            case (lhs, "+", "acc"):
                before = acc - int(lhs)
            case ("acc", "-", rhs):
                before = acc + int(rhs)
            case (lhs, "-", "acc"):
                before = int(lhs) - acc
            case _:
                raise RuntimeError

        if self.condition is not None:
            before_values = set()
            if self.condition.check(before):
                before_values.add(before)
            if not self.condition.check(acc):
                before_values.add(acc)
            return list(before_values)
        return [before]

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

    queue: deque[tuple[int, int]] = deque([(TARGET_VALUE, 0)])
    start_values = set()

    while queue:
        acc, instr_idx = queue.popleft()
        if instr_idx >= len(instructions):
            start_values.add(acc)
            continue

        instr = instructions[instr_idx]
        instr_idx += 1

        for new_acc in instr.eval_reversed(acc):
            queue.append((new_acc, instr_idx))

    print(len(start_values))
    print(sorted(start_values))


def main() -> None:
    with open("inputs/input-11-example.txt") as f:
        lines: list[str] = f.read().splitlines()

    instructions = [
        Instruction.parse(line)
        for line in lines
    ]

    # solve_part1(instructions)
    solve_part2(instructions)


if __name__ == "__main__":
    main()
