import socket
import threading

from game import GameSession

HOST = "127.0.0.1"
PORT = 5000


def handle_client(conn, addr):
    print(f"[+] Client conectat: {addr}")
    session = GameSession()
    f = conn.makefile("rw", encoding="utf-8", newline="\n")

    try:
        for line in f:
            line = line.strip()

            if line.upper() == "QUIT":
                f.write(session.summary() + "\n")
                f.flush()
                break

            response = session.handle(line)
            f.write(response + "\n")
            f.flush()
    except (ConnectionResetError, BrokenPipeError):
        pass
    finally:
        f.close()
        conn.close()
        print(f"[-] Client deconectat: {addr}")


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"Server pornit pe {HOST}:{PORT}")

        while True:
            conn, addr = server.accept()
            threading.Thread(
                target=handle_client, args=(conn, addr), daemon=True
            ).start()


if __name__ == "__main__":
    main()
