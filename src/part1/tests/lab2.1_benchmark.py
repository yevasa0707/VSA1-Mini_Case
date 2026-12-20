import time
import csv
import os
from statistics import mean

from print_queue import PrintQueue


def measure(operation, repeats=3):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        operation()
        times.append(time.perf_counter() - start)
    return mean(times)


def build_queue(size):
    q = PrintQueue()
    for i in range(size):
        q.enqueue(i + 1, f"Student{i}", (i % 50) + 1)
    return q


def benchmark():
    sizes = [100, 1000, 5000, 10000]
    repeats = 3
    results = []

    for size in sizes:
        print(f"Benchmark: {size} çap işi")

        results.append({
            "size": size,
            "operation": "enqueue_jobs",
            "time_seconds": measure(lambda: build_queue(size), repeats)
        })

        q = build_queue(size)

        results.append({
            "size": size,
            "operation": "dequeue_job",
            "time_seconds": measure(lambda: build_queue(size).dequeue(), repeats)
        })

        results.append({
            "size": size,
            "operation": "peek",
            "time_seconds": measure(lambda: q.peek(), repeats)
        })

        results.append({
            "size": size,
            "operation": "count_jobs",
            "time_seconds": measure(lambda: q.countJobs(), repeats)
        })

        results.append({
            "size": size,
            "operation": "display_queue",
            "time_seconds": measure(lambda: q.displayQueue(), repeats)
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
