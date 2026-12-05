from collections import deque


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


def main() -> None:
    with open("inputs/input-05.txt") as f:
        buttons = [button[1:-1] for button in f.read().split(" ")]

    numbers = set()
    part1_queue: deque[tuple[int, int]] = deque([(0, 3)])
    while part1_queue:
        state, steps_left = part1_queue.popleft()
        if steps_left == 0:
            numbers.add(state)
            continue
        for button in buttons:
            part1_queue.append((interpret_button(state, button), steps_left - 1))

    print(f"Part 1: {sum(numbers)}")

    numbers = set()
    part2_queue = deque([0])
    while part2_queue:
        state = part2_queue.popleft()
        for button in buttons:
            new_state = interpret_button(state, button)
            if new_state > 9999 or new_state in numbers:
                continue
            numbers.add(new_state)
            part2_queue.append(new_state)

    print(f"Part 2: {sum(numbers)}")


if __name__ == "__main__":
    main()
