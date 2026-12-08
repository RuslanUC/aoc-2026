def find_step_by_position(seed_len: int, upper_step_bound: int, pos: int) -> tuple[int, int]:
    lo = 1
    hi = upper_step_bound
    target_step = upper_step_bound
    target_step_start = None
    while lo < hi:
        i = (lo + hi) // 2
        step_start = seed_len + (i * (i - 1)) // 2
        step_end = seed_len + (i * (i + 1)) // 2
        # print(f"Step #{i}: {step_start}-{step_end}")
        if step_end > pos:
            if i < target_step:
                target_step = i
                target_step_start = step_start
            hi = i
        else:
            lo = i + 1

    if target_step_start is None:
        raise RuntimeError

    return target_step, target_step_start


def get_position_parent(step: int, step_start: int, pos: int) -> int:
    return 2 * step - 2 - (pos - step_start)


def calculate_password(seed: str, start: int, length: int) -> str:
    password = []

    for target_pos in range(start, start + length):
        target_step = float("inf")
        while target_step > 1:
            if target_pos < len(seed):
                break
            target_step, step_start = find_step_by_position(len(seed), target_pos, target_pos)
            target_pos = get_position_parent(target_step, step_start, target_pos)

        password.append(seed[target_pos])

    return "".join(password)


def main() -> None:
    with open("inputs/input-08.txt") as f:
        lines = f.read().splitlines()

    params = {}
    for line in lines:
        key, value = line.split(": ")
        params[key] = value

    seed = params["Seed"]
    start = int(params["Password start"]) - 1
    length = int(params["Password length"])

    part1_password = calculate_password(seed, start, length)
    print(f"Part 1: {part1_password}")

    start += 100000000000000
    part2_password = calculate_password(seed, start, length)
    print(f"Part 2: {part2_password}")


if __name__ == "__main__":
    main()
