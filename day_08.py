def main() -> None:
    with open("inputs/input-08.txt") as f:
        lines = f.read().splitlines()

    params = {}
    for line in lines:
        key, value = line.split(": ")
        params[key] = value

    password = params["Seed"]
    start = int(params["Password start"])
    length = int(params["Password length"])

    i = 1
    while True:
        password += password[i-1:i-1+i][::-1]
        i += 1
        if len(password) >= start + length - 1:
            print(password[start-1:start+length-1])
            break


if __name__ == "__main__":
    main()
