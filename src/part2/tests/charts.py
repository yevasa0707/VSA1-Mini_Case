from pathlib import Path
import csv
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


CSV_PATH = Path("results/benchmark.csv")
OUTPUT_DIR = Path("results")

SYSTEMS = ("Sıralı massiv", "Heap + heş")
COLORS = {
    "Sıralı massiv": "#C0392B",
    "Heap + heş": "#16897B",
}


def load_results(path=CSV_PATH):
    if not path.exists():
        raise FileNotFoundError(
            f"{path} tapılmadı. Əvvəl benchmark nəticələrini CSV faylına yaz."
        )

    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required = {"N", "system", "register_ms", "admit_ms", "lookup_ms"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(
                "CSV sütunları düzgün deyil. Gözlənilən sütunlar: "
                + ", ".join(sorted(required))
            )

        for row in reader:
            rows.append({
                "n": int(row["N"]),
                "system": row["system"],
                "register_ms": float(row["register_ms"]),
                "admit_ms": float(row["admit_ms"]),
                "lookup_ms": float(row["lookup_ms"]),
            })

    if not rows:
        raise ValueError("CSV faylında benchmark məlumatı yoxdur.")
    return rows


def grouped_values(rows, field, sizes):
    result = {}
    for system in SYSTEMS:
        values = []
        for n in sizes:
            match = next(
                (r[field] for r in rows if r["n"] == n and r["system"] == system),
                None,
            )
            if match is None:
                raise ValueError(f"{n} üçün '{system}' nəticəsi CSV-də yoxdur.")
            values.append(match)
        result[system] = values
    return result


def chart_registration(rows, output_dir=OUTPUT_DIR):
    sizes = sorted({r["n"] for r in rows})
    data = grouped_values(rows, "register_ms", sizes)
    x = list(range(len(sizes)))
    width = 0.36

    fig, ax = plt.subplots(figsize=(9, 5), constrained_layout=True)
    for offset, system in ((-width / 2, SYSTEMS[0]), (width / 2, SYSTEMS[1])):
        bars = ax.bar(
            [i + offset for i in x],
            data[system],
            width,
            color=COLORS[system],
            label=system,
        )
        for bar, value in zip(bars, data[system]):
            ax.annotate(
                f"{value:.1f}",
                (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                fontsize=8,
            )

    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{n:,}" for n in sizes])
    ax.set_xlabel("Müraciət sayı (N)")
    ax.set_ylabel("İcra müddəti, ms (loqarifmik)")
    ax.set_title("Müraciətlərin qeydiyyat müddətinin müqayisəsi")
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    path = output_dir / "chart_register.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def chart_operations(rows, output_dir=OUTPUT_DIR):
    sizes = sorted({r["n"] for r in rows})
    width = 0.36
    x = list(range(len(sizes)))

    fig, axes = plt.subplots(1, 2, figsize=(11, 5), constrained_layout=True)
    operations = [
        ("admit_ms", "Ən təcili müraciətin qəbulu", "Qəbul müddəti, ms"),
        ("lookup_ms", "FİN üzrə tarixçənin axtarışı", "Axtarış müddəti, ms"),
    ]

    for ax, (field, title, ylabel) in zip(axes, operations):
        data = grouped_values(rows, field, sizes)
        for offset, system in ((-width / 2, SYSTEMS[0]), (width / 2, SYSTEMS[1])):
            bars = ax.bar(
                [i + offset for i in x],
                data[system],
                width,
                color=COLORS[system],
                label=system,
            )
            for bar, value in zip(bars, data[system]):
                ax.annotate(
                    f"{value:.2f}",
                    (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4),
                    textcoords="offset points",
                    ha="center",
                    fontsize=7,
                )

        ax.set_yscale("log")
        ax.set_xticks(x)
        ax.set_xticklabels([f"{n:,}" for n in sizes])
        ax.set_xlabel("Müraciət sayı (N)")
        ax.set_ylabel(ylabel + " (loqarifmik)")
        ax.set_title(title)
        ax.grid(axis="y", alpha=0.3)

    axes[0].legend()
    path = output_dir / "chart_operations.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = load_results()
    registration = chart_registration(rows)
    operations = chart_operations(rows)
    print(f"Qrafik yaradıldı: {registration}")
    print(f"Qrafik yaradıldı: {operations}")


if __name__ == "__main__":
    main()
