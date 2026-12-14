import socket
import threading
import unittest

from game import GameSession, MIN_NUM, MAX_NUM
from server import handle_client
from client import send


class TestGameSession(unittest.TestCase):
    def setUp(self):
        self.session = GameSession()

    def test_initial_summary_and_guess_without_start(self):
        self.assertEqual(
            self.session.summary(),
            "Your best score this session: no completed rounds",
        )
        self.assertEqual(self.session.handle("GUESS 100"), "ERROR Send START first")

    def test_invalid_commands_and_parsing(self):
        for cmd in ["", "   ", "HELLO", "START 123", "GUESS", "GUESS 10 20"]:
            with self.subTest(cmd=cmd):
                self.assertEqual(self.session.handle(cmd), "ERROR Invalid input")

    def test_start_case_insensitive_and_whitespace(self):
        self.assertEqual(self.session.handle("  start  "), "READY")
        self.assertIsNotNone(self.session.secret)
        self.assertTrue(MIN_NUM <= self.session.secret <= MAX_NUM)

    def test_invalid_guess_values_do_not_increment_attempts(self):
        self.session.handle("START")
        self.session.secret = 250
        for bad in ["abc", "12.5", "-1", "501"]:
            with self.subTest(bad=bad):
                self.assertEqual(
                    self.session.handle(f"GUESS {bad}"), "ERROR Invalid input"
                )
        self.assertEqual(self.session.attempts, 0)

    def test_guess_comparisons_and_round_completion(self):
        self.session.handle("START")
        self.session.secret = 250

        self.assertEqual(self.session.handle("guess 0"), "TOO_LOW")
        self.assertEqual(self.session.handle("  GUESS   500 "), "TOO_HIGH")
        self.assertEqual(self.session.handle("GUESS 250"), "CORRECT 3 3")
        self.assertEqual(self.session.handle("GUESS 250"), "ERROR Send START first")
        self.assertEqual(
            self.session.summary(),
            "Your best score this session: 3 attempts",
        )

    def test_best_score_tracks_minimum_across_rounds(self):
        self.session.handle("START")
        self.session.secret = MIN_NUM
        self.assertEqual(self.session.handle(f"GUESS {MIN_NUM}"), "CORRECT 1 1")

        self.session.handle("START")
        self.session.secret = MAX_NUM
        self.assertEqual(self.session.handle(f"GUESS {MAX_NUM - 1}"), "TOO_LOW")
        self.assertEqual(self.session.handle(f"GUESS {MAX_NUM}"), "CORRECT 2 1")
        self.assertEqual(
            self.session.summary(),
            "Your best score this session: 1 attempts",
        )


class TestProtocolAndConcurrency(unittest.TestCase):
    def _play_binary_search(self, f):
        self.assertEqual(send(f, "START"), "READY")
        low, high = MIN_NUM, MAX_NUM
        steps = 0
        while True:
            mid = (low + high) // 2
            steps += 1
            resp = send(f, f"GUESS {mid}")
            if resp == "TOO_LOW":
                low = mid + 1
            elif resp == "TOO_HIGH":
                high = mid - 1
            else:
                self.assertTrue(resp.startswith("CORRECT "))
                break
        self.assertLessEqual(steps, 9)
        return steps

    def test_full_session_over_socket(self):
        srv_sock, cli_sock = socket.socketpair()
        t = threading.Thread(
            target=handle_client, args=(srv_sock, ("test", 0)), daemon=True
        )
        t.start()
        cf = cli_sock.makefile("rw", encoding="utf-8", newline="\n")
        try:
            steps = self._play_binary_search(cf)
            quit_resp = send(cf, "quit")
            self.assertEqual(
                quit_resp, f"Your best score this session: {steps} attempts"
            )
        finally:
            cf.close()
            cli_sock.close()
            t.join(timeout=2)

    def test_concurrent_clients(self):
        def run_client(conn):
            cf = conn.makefile("rw", encoding="utf-8", newline="\n")
            try:
                steps = self._play_binary_search(cf)
                summary = send(cf, "QUIT")
                self.assertEqual(
                    summary, f"Your best score this session: {steps} attempts"
                )
            finally:
                cf.close()
                conn.close()

        s1, c1 = socket.socketpair()
        s2, c2 = socket.socketpair()
        threads = [
            threading.Thread(target=handle_client, args=(s1, ("c1", 1)), daemon=True),
            threading.Thread(target=handle_client, args=(s2, ("c2", 2)), daemon=True),
            threading.Thread(target=run_client, args=(c1,), daemon=True),
            threading.Thread(target=run_client, args=(c2,), daemon=True),
        ]
        for th in threads:
            th.start()
        for th in threads:
            th.join(timeout=2)
            self.assertFalse(th.is_alive())


if __name__ == "__main__":
    unittest.main(verbosity=2)
