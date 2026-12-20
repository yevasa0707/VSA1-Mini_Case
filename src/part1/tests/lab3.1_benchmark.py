import time
import csv
import os
import contextlib
import io
from statistics import mean

from pharmacy_queue import PharmacyQueue


def measure(operation, repeats=3):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        operation()
        times.append(time.perf_counter() - start)
    return mean(times)


def build_queue(size):
    pharmacy = PharmacyQueue()
    for i in range(size):
        pharmacy.addCustomer(f"Customer{i}", f"Medicine{i % 100}")
    return pharmacy


def benchmark():
    sizes = [100, 1000, 5000, 10000]
    repeats = 3
    results = []

    for size in sizes:
        print(f"Benchmark: {size} müştəri")

        with contextlib.redirect_stdout(io.StringIO()):
            results.append({
                "size": size,
                "operation": "add_customers",
                "time_seconds": measure(lambda: build_queue(size), repeats)
            })

        with contextlib.redirect_stdout(io.StringIO()):
            results.append({
                "size": size,
                "operation": "serve_customer",
                "time_seconds": measure(
                    lambda: build_queue(size).serveCustomer(), repeats
                )
            })

        def remove_last_customer():
            q = build_queue(size)
            q.removeCustomer(f"Customer{size - 1}")

        with contextlib.redirect_stdout(io.StringIO()):
            results.append({
                "size": size,
                "operation": "remove_customer",
                "time_seconds": measure(remove_last_customer, repeats)
            })

        pharmacy = build_queue(size)

        results.append({
            "size": size,
            "operation": "count_customers",
            "time_seconds": measure(lambda: pharmacy.countCustomers(), repeats)
        })

        with contextlib.redirect_stdout(io.StringIO()):
            results.append({
                "size": size,
                "operation": "display_queue",
                "time_seconds": measure(lambda: pharmacy.displayQueue(), repeats)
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
