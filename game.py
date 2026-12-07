import random

MIN_NUM = 0
MAX_NUM = 500


class GameSession:
    """O sesiune = mai multe runde. Ține minte cel mai bun scor."""

    def __init__(self):
        self.secret = None
        self.attempts = 0
        self.best = None

    def start_round(self):
        self.secret = random.randint(MIN_NUM, MAX_NUM)
        self.attempts = 0

    def _check_guess(self, number):
        self.attempts += 1
        if number < self.secret:
            return "TOO_LOW"
        if number > self.secret:
            return "TOO_HIGH"
        if self.best is None or self.attempts < self.best:
            self.best = self.attempts
        response = f"CORRECT {self.attempts} {self.best}"
        self.secret = None
        return response

    def handle(self, line):
        parts = line.strip().split()
        if not parts:
            return "ERROR Invalid input"

        cmd = parts[0].upper()

        if cmd == "START" and len(parts) == 1:
            self.start_round()
            return "READY"

        if cmd == "GUESS" and len(parts) == 2:
            if self.secret is None:
                return "ERROR Send START first"
            try:
                number = int(parts[1])
            except ValueError:
                return "ERROR Invalid input"
            if not MIN_NUM <= number <= MAX_NUM:
                return "ERROR Invalid input"
            return self._check_guess(number)

        return "ERROR Invalid input"

    def summary(self):
        if self.best is None:
            return "Your best score this session: no completed rounds"
        return f"Your best score this session: {self.best} attempts"


if __name__ == "__main__":
    session = GameSession()
    for _ in range(3):
        print(session.handle("START"))
        low, high = MIN_NUM, MAX_NUM
        while True:
            mid = (low + high) // 2
            resp = session.handle(f"GUESS {mid}")
            print(f"GUESS {mid} -> {resp}")
            if resp == "TOO_LOW":
                low = mid + 1
            elif resp == "TOO_HIGH":
                high = mid - 1
            else:
                break
    print(session.handle("GUESS 999"))
    print(session.summary())
