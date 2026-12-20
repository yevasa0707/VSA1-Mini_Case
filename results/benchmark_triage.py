import csv
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from triage_system import HeapHashSystem, SortedArraySystem, build_dataset

SIZES = [1_000, 5_000, 10_000, 50_000, 100_000]
K_LOOKUP = 200
REPEAT = 3
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)

SYSTEMS = {
    "Sıralı massiv": SortedArraySystem,
    "Heap + heş": HeapHashSystem,
}
COLORS = {"Sıralı massiv": "#C0392B", "Heap + heş": "#16897B"}


def ms(fn):
    t0 = time.perf_counter()
    fn()
    return (time.perf_counter() - t0) * 1000.0


def measure(cls, dataset, lookup_sample):
    best_reg = best_adm = best_look = float("inf")
    for _ in range(REPEAT):
        system = cls()
        best_reg = min(best_reg, ms(lambda: [system.register(f, u, s) for f, u, s in dataset]))
        best_look = min(best_look, ms(lambda: [system.find_history(f) for f in lookup_sample]))
        n = len(system)
        best_adm = min(best_adm, ms(lambda: [system.admit() for _ in range(n)]))
    return best_reg, best_adm, best_look


def main():
    rows = []
    print(f"{'N':>8} {'Struktur':<15} {'register(ms)':>13} {'admit hamısı(ms)':>17} "
          f"{'admit/op(µs)':>13} {'lookup/op(µs)':>14}")
    for n in SIZES:
        dataset = build_dataset(n)
        rng = random.Random(77)
        fins = [f for f, _, _ in dataset]
        sample = [fins[rng.randrange(n)] for _ in range(K_LOOKUP)]
        for label, cls in SYSTEMS.items():
            t_reg, t_adm, t_look = measure(cls, dataset, sample)
            row = {
                "n": n,
                "system": label,
                "register_total_ms": t_reg,
                "register_per_op_us": t_reg / n * 1000,
                "admit_all_ms": t_adm,
                "admit_per_op_us": t_adm / n * 1000,
                "lookup_per_op_us": t_look / K_LOOKUP * 1000,
            }
            rows.append(row)
            print(f"{n:>8} {label:<15} {t_reg:>13.1f} {t_adm:>17.1f} "
                  f"{row['admit_per_op_us']:>13.2f} {row['lookup_per_op_us']:>14.2f}")

    csv_path = os.path.join(OUT, "benchmark_triage.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in r.items()})

    def col(system, key):
        return [r[key] for r in rows if r["system"] == system]

    def chart(key, ylabel, title, fname, logy=True):
        plt.figure(figsize=(7.5, 4.8))
        for label in SYSTEMS:
            plt.plot(SIZES, col(label, key), "o-", color=COLORS[label], label=label)
        plt.xscale("log")
        if logy:
            plt.yscale("log")
        plt.xlabel("Müraciət sayı N (loqarifmik)")
        plt.ylabel(ylabel)
        plt.title(title)
        plt.grid(True, which="both", alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(OUT, fname), dpi=150)
        plt.close()

    chart("register_total_ms", "Ümumi vaxt, ms (loqarifmik)",
          "N müraciətin qeydiyyatı", "chart_triage_register.png")
    chart("admit_per_op_us", "Bir qəbul, µs (loqarifmik)",
          "Ən təcili xəstənin qəbulu (admit)", "chart_triage_admit.png")
    chart("lookup_per_op_us", "Bir axtarış, µs (loqarifmik)",
          "FİN üzrə tarixçə axtarışı (find_history)", "chart_triage_lookup.png")

    print("Yazıldı:", OUT)


if __name__ == "__main__":
    main()
