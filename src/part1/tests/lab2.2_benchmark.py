import time
import csv
import os
from statistics import mean

from undo_stack import UndoStack


def measure(operation, repeats=3):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        operation()
        times.append(time.perf_counter() - start)
    return mean(times)


def build_stack(size):
    stack = UndoStack()
    for i in range(size):
        stack.pushAction(i + 1, f"Action{i}")
    return stack


def benchmark():
    sizes = [100, 1000, 5000, 10000]
    repeats = 3
    results = []

    for size in sizes:
        print(f"Benchmark: {size} əməl")

        results.append({
            "size": size,
            "operation": "push_actions",
            "time_seconds": measure(lambda: build_stack(size), repeats)
        })

        results.append({
            "size": size,
            "operation": "undo_action",
            "time_seconds": measure(lambda: build_stack(size).undoAction(), repeats)
        })

        stack = build_stack(size)

        results.append({
            "size": size,
            "operation": "current_action",
            "time_seconds": measure(lambda: stack.currentAction(), repeats)
        })

        results.append({
            "size": size,
            "operation": "count_actions",
            "time_seconds": measure(lambda: stack.countActions(), repeats)
        })

        results.append({
            "size": size,
            "operation": "display_history",
            "time_seconds": measure(lambda: stack.displayHistory(), repeats)
        })

    os.makedirs("results", exist_ok=True)
    output_file = os.path.join("results", "benchmark.csv")

    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["size", "operation", "time_seconds"]
        )
        writer.writeheader()
        writer.writerows(results)

    print(f"Benchmark tamamlandı. Nəticələr: {output_file}")
    print("\nƏməliyyat vaxtları:")
    for row in results:
        print(
            f'{row["size"]:>6} | {row["operation"]:<18} | '
            f'{row["time_seconds"]:.6f} saniyə'
        )


if __name__ == "__main__":
    benchmark()
