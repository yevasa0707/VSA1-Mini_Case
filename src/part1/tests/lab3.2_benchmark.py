import io
import random
import time
from collections import deque
from contextlib import redirect_stdout

from bus_queue import BusQueue, Passenger

SIZES = [1_000, 10_000, 50_000]
REPEAT = 3  
random.seed(42)

class BusQueueDeque:
    def __init__(self):
        self.priority = deque()
        self.normal = deque()

    def addPassenger(self, name, age):
        p = Passenger(name, age)
        if age > 65:
            self.priority.append(p)
        else:
            self.normal.append(p)

    def boardPassenger(self):
        if self.priority:
            return self.priority.popleft()
        elif self.normal:
            return self.normal.popleft()
        return None

    def countPassengers(self):
        return len(self.priority) + len(self.normal)


def silent(func, *args):
    """print() çıxışını gizlədərək funksiyanı çağırır."""
    with redirect_stdout(io.StringIO()):
        return func(*args)


def make_ages(n):
    return [random.randint(66, 90) if random.random() < 0.3
            else random.randint(5, 65) for _ in range(n)]


def best_of(func, repeat=REPEAT):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        func()
        best = min(best, time.perf_counter() - t0)
    return best


def fill(bus, ages, quiet=True):
    for i, age in enumerate(ages):
        if quiet:
            silent(bus.addPassenger, f"P{i}", age)
        else:
            bus.addPassenger(f"P{i}", age)


def bench_add(n, ages):
    def run():
        fill(BusQueue(), ages)
    return best_of(run)


def bench_board(n, ages):
    best = float("inf")
    for _ in range(REPEAT):
        bus = BusQueue()
        fill(bus, ages)
        t0 = time.perf_counter()
        for _ in range(n):
            silent(bus.boardPassenger)
        best = min(best, time.perf_counter() - t0)
    return best


def bench_count(n, ages):
    bus = BusQueue()
    fill(bus, ages)

    def run():
        for _ in range(1000):
            bus.countPassengers()
    return best_of(run) / 1000


def bench_display(n, ages):
    bus = BusQueue()
    fill(bus, ages)
    return best_of(lambda: silent(bus.displayQueue))


def bench_board_deque(n, ages):
    best = float("inf")
    for _ in range(REPEAT):
        bus = BusQueueDeque()
        for i, age in enumerate(ages):
            bus.addPassenger(f"P{i}", age)
        t0 = time.perf_counter()
        for _ in range(n):
            bus.boardPassenger()
        best = min(best, time.perf_counter() - t0)
    return best


def fmt(seconds):
    if seconds < 1e-3:
        return f"{seconds * 1e6:9.2f} µs"
    if seconds < 1:
        return f"{seconds * 1e3:9.2f} ms"
    return f"{seconds:9.2f} s "


def main():
    print("BusQueue benchmark (ən yaxşı nəticə, %d təkrar)\n" % REPEAT)
    header = (f"{'N':>8} | {'add (hamısı)':>14} | {'board (hamısı)':>14} | "
              f"{'board deque':>14} | {'count (1 çağ.)':>14} | {'display':>12}")
    print(header)
    print("-" * len(header))

    for n in SIZES:
        ages = make_ages(n)
        t_add = bench_add(n, ages)
        t_board = bench_board(n, ages)
        t_board_dq = bench_board_deque(n, ages)
        t_count = bench_count(n, ages)
        t_display = bench_display(n, ages)
        print(f"{n:>8} | {fmt(t_add):>14} | {fmt(t_board):>14} | "
              f"{fmt(t_board_dq):>14} | {fmt(t_count):>14} | {fmt(t_display):>12}")

    print("\nQeyd: 'board' list.pop(0) ilə O(n), 'board deque' isə popleft() ilə O(1)-dir.")
    print("N böyüdükcə iki sütun arasındakı fərq artmalıdır.")


if __name__ == "__main__":
    main()
