def start_repl() -> None:
    while True:
        command = input("db > ")

        if command == ".exit":
            break

        print(command)
