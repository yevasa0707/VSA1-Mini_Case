import time
import random
import csv
import os
from statistics import mean

from main import StudentNode, add_student, delete_student, show_all, show_above_80, search_by_name, count_students


def build_list(size):
    head = None
    for i in range(size):
        head = add_student(head, f"ID{i}", f"Student{i}", random.uniform(50, 100))
    return head


def measure(operation, repeats=3):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        operation()
        times.append(time.perf_counter() - start)
    return mean(times)


def run_benchmark():
    sizes = [100, 1000, 5000, 10000]
    repeats = 3
    results = []

    import contextlib
    import io

    for size in sizes:
        print(f"Benchmark: {size} telebe")

        results.append({
            "size": size,
            "operation": "build_list_add",
            "time_seconds": measure(lambda: build_list(size), repeats)
        })

        head = build_list(size)
        target_name = f"Student{size // 2}"
        target_id = f"ID{size // 2}"

        results.append({
            "size": size,
            "operation": "search_by_name",
            "time_seconds": measure(lambda: search_by_name(head, target_name), repeats)
        })

        results.append({
            "size": size,
            "operation": "delete_student",
            "time_seconds": measure(
                lambda: delete_student(build_list(size), target_id), repeats
            )
        })

        results.append({
            "size": size,
            "operation": "count_students",
            "time_seconds": measure(lambda: count_students(head), repeats)
        })

        with contextlib.redirect_stdout(io.StringIO()):
            results.append({
                "size": size,
                "operation": "show_all",
                "time_seconds": measure(lambda: show_all(head), repeats)
            })
            results.append({
                "size": size,
                "operation": "show_above_80",
                "time_seconds": measure(lambda: show_above_80(head), repeats)
            })

    os.makedirs("results", exist_ok=True)
    output_file = os.path.join("results", "benchmark.csv")

    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["size", "operation", "time_seconds"])
        writer.writeheader()
        writer.writerows(results)

    print(f"Benchmark tamamlandı. Nəticələr: {output_file}")
    print("\nNəticələr:")
    for row in results:
        print(
            f'{row["size"]:>6} | {row["operation"]:<18} | '
            f'{row["time_seconds"]:.6f} saniyə'
        )


if __name__ == "__main__":
    run_benchmark()
