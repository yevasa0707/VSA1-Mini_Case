import argparse
import csv
import random
import time
from pathlib import Path

from linked_list import (
    append, prepend, search, delete, length,
    find_max, find_min, reverse,
)

DEFAULT_SIZES = (1000, 5000, 10000)
DEFAULT_REPEAT = 3
OUTPUT_FILE = Path("results/benchmark.csv")


def build_list(values):
    head = None
    for value in values:
        head = append(head, value)
    return head


def elapsed_ms(function):
    start = time.perf_counter()
    function()
    return (time.perf_counter() - start) * 1000


def benchmark_one(n, seed=2026):
    rng = random.Random(seed)
    values = [rng.randint(1, n * 10) for _ in range(n)]
    target = values[-1] if values else None

    results = {}

    results["build_append_ms"] = elapsed_ms(lambda: build_list(values))

    base = build_list(values)
    results["prepend_ms"] = elapsed_ms(lambda: prepend(base, -1))

    base = build_list(values)
    results["search_ms"] = elapsed_ms(lambda: search(base, target))

    base = build_list(values)
    results["delete_ms"] = elapsed_ms(lambda: delete(base, target))

    base = build_list(values)
    results["length_ms"] = elapsed_ms(lambda: length(base))

    base = build_list(values)
    results["find_max_ms"] = elapsed_ms(lambda: find_max(base))

    base = build_list(values)
    results["find_min_ms"] = elapsed_ms(lambda: find_min(base))

    base = build_list(values)
    results["reverse_ms"] = elapsed_ms(lambda: reverse(base))

    return results


def run_benchmark(sizes=DEFAULT_SIZES, repeat=DEFAULT_REPEAT):
    rows = []
    operation_names = [
        "build_append_ms", "prepend_ms", "search_ms", "delete_ms",
        "length_ms", "find_max_ms", "find_min_ms", "reverse_ms",
    ]

    print(f"{'N':>10} " + " ".join(f"{name:>18}" for name in operation_names))
    print("-" * (10 + 19 * len(operation_names)))

    for n in sizes:
        runs = [benchmark_one(n, seed=2026 + i) for i in range(repeat)]
        averages = {
            name: sum(run[name] for run in runs) / repeat
            for name in operation_names
        }

        row = {"N": n, **averages, "repeat": repeat}
        rows.append(row)
        print(f"{n:>10,} " + " ".join(f"{averages[name]:>18.3f}" for name in operation_names))

    write_csv(rows)
    print(f"\nCSV nəticələri yazıldı: {OUTPUT_FILE}")
    return rows


def write_csv(rows, path=OUTPUT_FILE):
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = [
        "N", "build_append_ms", "prepend_ms", "search_ms", "delete_ms",
        "length_ms", "find_max_ms", "find_min_ms", "reverse_ms", "repeat",
    ]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def parse_args():
    parser = argparse.ArgumentParser(description="Singly linked list benchmark")
    parser.add_argument("--sizes", nargs="+", type=int, default=list(DEFAULT_SIZES))
    parser.add_argument("--repeat", type=int, default=DEFAULT_REPEAT)
    return parser.parse_args()


def main():
    args = parse_args()
    if any(n <= 0 for n in args.sizes):
        raise SystemExit("Ölçülər 0-dan böyük olmalıdır.")
    if args.repeat <= 0:
        raise SystemExit("Təkrar sayı 0-dan böyük olmalıdır.")
    run_benchmark(tuple(args.sizes), args.repeat)


if __name__ == "__main__":
    main()
