from __future__ import annotations

import argparse
import csv
import random
import string
import time
from pathlib import Path

from main import SortedArraySystem, HeapHashSystem


DEFAULT_SIZES = (1000, 10000, 100000)
DEFAULT_ADMIT_COUNT = 500
DEFAULT_LOOKUP_COUNT = 400
DEFAULT_REPEAT = 3
OUTPUT_FILE = Path("results/benchmark.csv")


def build_dataset(n: int, seed: int = 2026):
    rng = random.Random(seed)
    alphabet = string.ascii_uppercase + string.digits
    dataset = []
    used_fins = set()

    while len(dataset) < n:
        fin = "".join(rng.choice(alphabet) for _ in range(7))
        if fin in used_fins:
            continue
        used_fins.add(fin)
        dataset.append((fin, rng.randint(1, 10), len(dataset)))

    return dataset


def elapsed_ms(function):
    start = time.perf_counter()
    function()
    return (time.perf_counter() - start) * 1000.0


def benchmark_one(system_class, dataset, admit_count, lookup_count, seed=77):
    system = system_class()

    register_ms = elapsed_ms(
        lambda: [system.register(fin, urgency, seq)
                 for fin, urgency, seq in dataset]
    )

    actual_admit_count = min(admit_count, len(dataset))
    admit_ms = elapsed_ms(
        lambda: [system.admit() for _ in range(actual_admit_count)]
    )

    fins = [fin for fin, _, _ in dataset]
    rng = random.Random(seed)
    lookup_fins = [fins[rng.randrange(len(fins))] for _ in range(lookup_count)]

    lookup_ms = elapsed_ms(
        lambda: [system.find_history(fin) for fin in lookup_fins]
    )

    return {
        "register_ms": register_ms,
        "admit_ms": admit_ms,
        "lookup_ms": lookup_ms,
    }


def run_benchmark(
    sizes=DEFAULT_SIZES,
    admit_count=DEFAULT_ADMIT_COUNT,
    lookup_count=DEFAULT_LOOKUP_COUNT,
    repeat=DEFAULT_REPEAT,
):
    rows = []

    systems = [
        ("Sıralı massiv", SortedArraySystem),
        ("Heap + heş", HeapHashSystem),
    ]

    print(
        f"{'N':>10} {'Struktur':<20} {'Qeydiyyat (ms)':>16} "
        f"{'Qəbul (ms)':>14} {'Tarixçə (ms)':>15}"
    )
    print("-" * 80)

    for n in sizes:
        dataset = build_dataset(n)

        for label, system_class in systems:
            measurements = []
            for run in range(repeat):
                result = benchmark_one(
                    system_class,
                    dataset,
                    admit_count,
                    lookup_count,
                    seed=77 + run,
                )
                measurements.append(result)

         
            average = {
                key: sum(item[key] for item in measurements) / repeat
                for key in ("register_ms", "admit_ms", "lookup_ms")
            }

            row = {
                "N": n,
                "system": label,
                "register_ms": average["register_ms"],
                "admit_ms": average["admit_ms"],
                "lookup_ms": average["lookup_ms"],
                "repeat": repeat,
                "admit_count": min(admit_count, n),
                "lookup_count": lookup_count,
            }
            rows.append(row)

            print(
                f"{n:>10,} {label:<20} "
                f"{average['register_ms']:>16.2f} "
                f"{average['admit_ms']:>14.2f} "
                f"{average['lookup_ms']:>15.2f}"
            )

    write_csv(rows)
    print(f"\nCSV nəticələri yazıldı: {OUTPUT_FILE}")
    return rows


def write_csv(rows, path=OUTPUT_FILE):
    path.parent.mkdir(parents=True, exist_ok=True)

    columns = [
        "N",
        "system",
        "register_ms",
        "admit_ms",
        "lookup_ms",
        "repeat",
        "admit_count",
        "lookup_count",
    ]

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                **row,
                "register_ms": f"{row['register_ms']:.4f}",
                "admit_ms": f"{row['admit_ms']:.4f}",
                "lookup_ms": f"{row['lookup_ms']:.4f}",
            })


def parse_args():
    parser = argparse.ArgumentParser(
        description="Sıralı massiv və Heap + Hash sistemlərinin benchmark müqayisəsi"
    )
    parser.add_argument(
        "--sizes",
        nargs="+",
        type=int,
        default=list(DEFAULT_SIZES),
        help="Benchmark ölçüləri, məsələn: --sizes 1000 10000 100000",
    )
    parser.add_argument(
        "--admit-count",
        type=int,
        default=DEFAULT_ADMIT_COUNT,
        help="Hər sistemdən qəbul ediləcək müraciət sayı",
    )
    parser.add_argument(
        "--lookup-count",
        type=int,
        default=DEFAULT_LOOKUP_COUNT,
        help="FİN tarixçəsi axtarışlarının sayı",
    )
    parser.add_argument(
        "--repeat",
        type=int,
        default=DEFAULT_REPEAT,
        help="Hər testin təkrar sayı; nəticədə orta vaxt hesablanır",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if any(size <= 0 for size in args.sizes):
        raise SystemExit("Benchmark ölçüləri 0-dan böyük olmalıdır.")
    if args.admit_count < 0 or args.lookup_count < 0:
        raise SystemExit("Qəbul və axtarış sayları mənfi ola bilməz.")
    if args.repeat <= 0:
        raise SystemExit("Təkrar sayı ən azı 1 olmalıdır.")

    run_benchmark(
        sizes=tuple(args.sizes),
        admit_count=args.admit_count,
        lookup_count=args.lookup_count,
        repeat=args.repeat,
    )


if __name__ == "__main__":
    main()
