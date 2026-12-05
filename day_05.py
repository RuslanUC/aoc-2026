import itertools
from typing import Iterable


def interpret_button(state: int, button: str) -> int:
    if button.isdigit():
        return state * 10 + int(button)
    elif button.startswith("*"):
        return state * int(button[1:])
    elif button.startswith("/"):
        return state // int(button[1:])
    elif "->" in button:
        find, replace = button.split("->")
        return int(str(state).replace(find, replace))
    elif button == "oct":
        return int(oct(state)[2:])
    elif button == "bksp":
        return state // 10

    raise RuntimeError


def count_possible_numbers_part1(buttons: list[str], state: int, numbers: set[int], steps_left: int) -> None:
    if steps_left == 0:
        numbers.add(state)
        return

    for button in buttons:
        count_possible_numbers_part1(buttons, interpret_button(state, button), numbers, steps_left - 1)


def main() -> None:
    with open("inputs/input-05-example.txt") as f:
        buttons = [button[1:-1] for button in f.read().split(" ")]

    numbers = set()
    count_possible_numbers_part1(buttons, 0, numbers, 3)
    print(f"Part 1: {sum(numbers)}")


if __name__ == "__main__":
    main()
