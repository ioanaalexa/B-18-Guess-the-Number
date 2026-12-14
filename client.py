import socket

HOST = "127.0.0.1"
PORT = 5000


def send(f, message):
    f.write(message + "\n")
    f.flush()
    return f.readline().strip()


def play_round(f):
    send(f, "START")
    while True:
        text = input("Introdu un număr (0-500): ").strip()
        response = send(f, f"GUESS {text}")

        if response == "TOO_LOW":
            print("The number is higher.")
        elif response == "TOO_HIGH":
            print("The number is lower.")
        elif response.startswith("CORRECT"):
            _, attempts, best = response.split()
            print(f"Correct! You found it in {attempts} attempts. Best: {best} attempts.")
            return
        elif response.startswith("ERROR"):
            print(f"Warning: {response[6:]}")
        elif response == "":
            print("Serverul a închis conexiunea.")
            raise SystemExit
        else:
            print(f"Răspuns neașteptat: {response}")


def main():
    try:
        sock = socket.create_connection((HOST, PORT))
    except ConnectionRefusedError:
        print("Nu mă pot conecta. Pornește întâi server.py.")
        return

    f = sock.makefile("rw", encoding="utf-8", newline="\n")
    try:
        while True:
            play_round(f)
            again = input("Play again? (y/n): ").strip().lower()
            if again != "y":
                break
        print(send(f, "QUIT"))
    finally:
        f.close()
        sock.close()


if __name__ == "__main__":
    main()
