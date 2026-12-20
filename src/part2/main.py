from __future__ import annotations

import argparse
import random
import string
import time
from dataclasses import dataclass, field


@dataclass
class EmergencyRequest:
    fin: str
    urgency: int
    seq: int

    @property
    def priority_key(self):

        return (self.urgency, -self.seq)


def validate(fin, urgency):

    if not isinstance(fin, str) or not fin:
        raise ValueError("FİN-kod boş ola bilməz")
    if not isinstance(urgency, int) or not (1 <= urgency <= 10):
        raise ValueError(f"Təcililik 1-10 aralığında olmalıdır: {urgency!r}")


class LinearHashTable:


    _FNV_OFFSET = 2166136261
    _FNV_PRIME = 16777619
    _MASK = 0xFFFFFFFF  

    def __init__(self, initial_capacity=1024):
        self._capacity = max(1, initial_capacity)
        self._buckets = [[] for _ in range(self._capacity)]
        self._size = 0

    def _hash(self, key):
        h = self._FNV_OFFSET
        for ch in key:
            h ^= ord(ch)
            h = (h * self._FNV_PRIME) & self._MASK
        return h % self._capacity

    def put(self, key, value):
        idx = self._hash(key)
        for pair in self._buckets[idx]:
            if pair[0] == key:
                pair[1] = value
                return
        self._buckets[idx].append([key, value])
        self._size += 1
        if self._size > self._capacity * 0.75:
            self._resize(2 * self._capacity)

    def get(self, key):
        idx = self._hash(key)
        for pair in self._buckets[idx]:
            if pair[0] == key:
                return pair[1]
        return None

    def contains(self, key):
        return self.get(key) is not None

    def _resize(self, new_capacity):
        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = [[] for _ in range(new_capacity)]
        self._size = 0
        for bucket in old_buckets:
            for key, value in bucket:
                self.put(key, value)

    def __len__(self):
        return self._size

    @property
    def capacity(self):
        return self._capacity


class TriageMaxHeap:

    def __init__(self):
        self._items = []

    def __len__(self):
        return len(self._items)

    def push(self, entry):
        self._items.append(entry)
        i = len(self._items) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self._items[i][:2] > self._items[parent][:2]:
                self._items[i], self._items[parent] = self._items[parent], self._items[i]
                i = parent
            else:
                break

    def pop(self):
        if not self._items:
            return None
        top = self._items[0]
        last = self._items.pop()
        if self._items:
            self._items[0] = last
            self._sift_down(0)
        return top

    def peek(self):
        return self._items[0] if self._items else None

    def _sift_down(self, i):
        n = len(self._items)
        while True:
            left, right = 2 * i + 1, 2 * i + 2
            largest = i
            if left < n and self._items[left][:2] > self._items[largest][:2]:
                largest = left
            if right < n and self._items[right][:2] > self._items[largest][:2]:
                largest = right
            if largest == i:
                return
            self._items[i], self._items[largest] = self._items[largest], self._items[i]
            i = largest


class SortedArraySystem:

    def __init__(self):
        self._queue = []    
        self._records = []     

    def register(self, fin, urgency, seq):
        validate(fin, urgency)
        request = EmergencyRequest(fin, urgency, seq)
        key = request.priority_key
        lo, hi = 0, len(self._queue)
        while lo < hi:
            mid = (lo + hi) // 2
            if self._queue[mid].priority_key < key:
                hi = mid
            else:
                lo = mid + 1
        self._queue.insert(lo, request)
        self._records.append((fin, request))
        return request

    def admit(self):
        if not self._queue:
            return None
        return self._queue.pop(0)

    def find_history(self, fin):
        return [req for fin_key, req in self._records if fin_key == fin]

    def __len__(self):
        return len(self._queue)

class HeapHashSystem:

    def __init__(self):
        self._heap = TriageMaxHeap()
        self._history = LinearHashTable()

    def register(self, fin, urgency, seq):
        validate(fin, urgency)
        request = EmergencyRequest(fin, urgency, seq)
        self._heap.push((urgency, -seq, request))
        visits = self._history.get(fin)
        if visits is None:
            self._history.put(fin, [request])
        else:
            visits.append(request)
        return request

    def admit(self):
        entry = self._heap.pop()
        return entry[2] if entry else None

    def find_history(self, fin):
        return self._history.get(fin) or []

    def __len__(self):
        return len(self._heap)

def _both_systems():
    return SortedArraySystem(), HeapHashSystem()


def run_tests():
    passed = 0
    total = 0

    def check(name, fn):
        nonlocal passed, total
        total += 1
        fn()
        passed += 1
        print(f"  PASS  {name}")

    def test_admit_empty_returns_none():
        for system in _both_systems():
            assert system.admit() is None

    def test_single_request_lifecycle():
        for system in _both_systems():
            req = system.register("1ABC234", 5, seq=1)
            admitted = system.admit()
            assert admitted is req and admitted.fin == "1ABC234"
            assert system.admit() is None

    def test_invalid_urgency_rejected():
        for system in _both_systems():
            for bad in (0, -3, 11, 2.5, "beş"):
                try:
                    system.register("1ABC234", bad, seq=1)
                except ValueError:
                    pass
                else:
                    raise AssertionError(f"{bad!r} qəbul olunmadı")
            try:
                system.register("", 5, seq=1)  
            except ValueError:
                pass
            else:
                raise AssertionError("boş FİN qəbul olunmadı")

    def test_priority_order():
        for system in _both_systems():
            system.register("AAA1111", 3, seq=1)
            system.register("BBB2222", 10, seq=2)
            system.register("CCC3333", 7, seq=3)
            order = [system.admit().urgency for _ in range(3)]
            assert order == [10, 7, 3], order

    def test_same_urgency_fifo():
        for system in _both_systems():
            for i in range(5):
                system.register(f"FIN{i}00", 4, seq=i)
            fins = [system.admit().fin for _ in range(5)]
            assert fins == [f"FIN{i}00" for i in range(5)], fins

    def test_sorted_urgency_input():
        for system in _both_systems():
            for u in range(1, 11):
                system.register(f"FIN{u:03d}", u, seq=u)
            order = [system.admit().urgency for _ in range(10)]
            assert order == list(range(10, 0, -1)), order

    def test_reverse_urgency_input():
        for system in _both_systems():
            for u in range(10, 0, -1):
                system.register(f"FIN{u:03d}", u, seq=11 - u)
            order = [system.admit().urgency for _ in range(10)]
            assert order == list(range(10, 0, -1)), order

    def test_duplicate_fins_share_history():
        for system in _both_systems():
            system.register("DUP0007", 5, seq=1)
            system.register("DUP0007", 8, seq=2)
            system.register("DUP0007", 2, seq=3)
            history = system.find_history("DUP0007")
            assert [r.urgency for r in history] == [5, 8, 2], history
            assert system.find_history("YOX0009") == []

    def test_history_survives_admission():
        for system in _both_systems():
            system.register("KEEP001", 9, seq=1)
            system.register("KEEP001", 3, seq=2)
            assert system.admit() is not None
            history = system.find_history("KEEP001")
            assert [r.urgency for r in history] == [9, 3], history

    def test_admissions_decrease_priority():
        rng = random.Random(42)
        for system in _both_systems():
            for seq in range(200):
                system.register(f"F{seq:04d}", rng.randint(1, 10), seq=seq)
            prev = (11, -1)
            for _ in range(200):
                req = system.admit()
                key = req.priority_key
                assert key <= prev, f"{key} > {prev}"
                prev = key

    def test_hash_table_find_all():
        table = LinearHashTable(initial_capacity=16)
        for i in range(500):
            table.put(f"KEY{i:04d}", i * 2)
        for i in range(500):
            assert table.get(f"KEY{i:04d}") == i * 2
        assert table.get("YOXDUR") is None and len(table) == 500

    def test_hash_table_resize():
        table = LinearHashTable(initial_capacity=8)
        assert table.capacity == 8
        for i in range(3000):  
            table.put(f"K{i:05d}", i)
        assert table.capacity > 1000
        for i in (0, 1, 500, 2999):
            assert table.get(f"K{i:05d}") == i
        assert len(table) == 3000

    def test_heap_bubbling_max_first():
        heap = TriageMaxHeap()
        rng = random.Random(7)
        best = (-1, 1)
        for seq in range(100):
            urg = rng.randint(1, 10)
            heap.push((urg, -seq, urg))
            if (urg, -seq) > best:
                best = (urg, -seq)
        assert heap.peek()[:2] == best

    def test_systems_agree():
        rng = random.Random(99)
        a, b = _both_systems()
        for op in range(200):
            if op % 3 == 2 and len(a) > 0:
                x, y = a.admit(), b.admit()
                assert x.fin == y.fin and x.seq == y.seq
            else:
                fin = f"F{rng.randint(0, 40):03d}"  
                urg, seq = rng.randint(1, 10), op
                a.register(fin, urg, seq)
                b.register(fin, urg, seq)

        while len(a):
            x, y = a.admit(), b.admit()
            assert x is not None and y is not None
            assert x.fin == y.fin and x.urgency == y.urgency and x.seq == y.seq
        assert len(b) == 0
        for i in range(41):
            fin = f"F{i:03d}"
            ha = [r.seq for r in a.find_history(fin)]
            hb = [r.seq for r in b.find_history(fin)]
            assert ha == hb, (fin, ha, hb)

    def test_stress_1000_agreement():
        rng = random.Random(2026)
        a, b = _both_systems()
        fins = [f"S{i:04d}" for i in range(300)]
        for step in range(1000):
            roll = rng.random()
            if roll < 0.55:
                fin, urg, seq = rng.choice(fins), rng.randint(1, 10), step
                ra, rb = a.register(fin, urg, seq), b.register(fin, urg, seq)
                assert ra.priority_key == rb.priority_key
            elif roll < 0.85 and len(a):
                x, y = a.admit(), b.admit()
                assert x.fin == y.fin and x.seq == y.seq
            else:
                fin = rng.choice(fins)
                assert [r.seq for r in a.find_history(fin)] == \
                       [r.seq for r in b.find_history(fin)]
        while len(a):
            x, y = a.admit(), b.admit()
            assert x.fin == y.fin and x.seq == y.seq

    for name, fn in [
        ("test_admit_empty_returns_none", test_admit_empty_returns_none),
        ("test_single_request_lifecycle", test_single_request_lifecycle),
        ("test_invalid_urgency_rejected", test_invalid_urgency_rejected),
        ("test_priority_order", test_priority_order),
        ("test_same_urgency_fifo", test_same_urgency_fifo),
        ("test_sorted_urgency_input", test_sorted_urgency_input),
        ("test_reverse_urgency_input", test_reverse_urgency_input),
        ("test_duplicate_fins_share_history", test_duplicate_fins_share_history),
        ("test_history_survives_admission", test_history_survives_admission),
        ("test_admissions_decrease_priority", test_admissions_decrease_priority),
        ("test_hash_table_find_all", test_hash_table_find_all),
        ("test_hash_table_resize", test_hash_table_resize),
        ("test_heap_bubbling_max_first", test_heap_bubbling_max_first),
        ("test_systems_agree", test_systems_agree),
        ("test_stress_1000_agreement", test_stress_1000_agreement),
    ]:
        check(name, fn)

    print(f"{passed} / {total} test uğurla keçdi.")
    return passed == total

BENCHMARK_SIZES = (1000, 10000, 100000)
K_ADMIT = 500    
K_LOOKUP = 400   


def build_dataset(n, seed=2026):
    rng = random.Random(seed)
    alphabet = string.ascii_uppercase + string.digits
    dataset = []
    used = set()
    while len(dataset) < n:
        fin = "".join(rng.choice(alphabet) for _ in range(7))
        if fin in used:
            continue
        used.add(fin)
        dataset.append((fin, rng.randint(1, 10), len(dataset)))
    return dataset


def _time_ms(fn):
    start = time.perf_counter()
    fn()
    return (time.perf_counter() - start) * 1000.0


def measure_system(system, dataset, k_admit, k_lookup, rng):
    t_register = _time_ms(lambda: [system.register(f, u, s) for f, u, s in dataset])

    t_admit = _time_ms(lambda: [system.admit() for _ in range(k_admit)])

    fins = [f for f, _, _ in dataset]
    lookup_sample = [fins[rng.randrange(len(fins))] for _ in range(k_lookup)]
    t_lookup = _time_ms(lambda: [system.find_history(f) for f in lookup_sample])
    return t_register, t_admit, t_lookup


def run_benchmark(sizes=BENCHMARK_SIZES):
    rows = []
    print(f"{'N':>8} {'Struktur':<22} {'Qeydiyyat (ms)':>16} "
          f"{'Qəbul (ms)':>12} {'Axtarış (ms)':>13}")
    for n in sizes:
        dataset = build_dataset(n)
        rng = random.Random(77)
        for label, system in (("Sıralı massiv", SortedArraySystem()),
                              ("Heap + heş", HeapHashSystem())):
            t_reg, t_adm, t_look = measure_system(system, dataset, K_ADMIT, K_LOOKUP, rng)
            rows.append({"n": n, "system": label,
                         "register_ms": t_reg, "admit_ms": t_adm,
                         "lookup_ms": t_look})
            print(f"{n:>8} {label:<22} {t_reg:>16.1f} "
                  f"{t_adm:>12.2f} {t_look:>13.2f}")
    _write_csv(rows)
    _make_charts(rows)
    return rows


def _write_csv(rows):
    import csv
    import os
    os.makedirs("results", exist_ok=True)
    with open("results/benchmark.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["N", "system", "register_ms", "admit_ms", "lookup_ms"])
        for r in rows:
            writer.writerow([r["n"], r["system"],
                             f"{r['register_ms']:.2f}",
                             f"{r['admit_ms']:.2f}",
                             f"{r['lookup_ms']:.2f}"])
    print("Yazıldı: results/benchmark.csv")


def _make_charts(rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib yoxdur — qrafiklər ötürüldü.")
        return
    import os
    os.makedirs("results", exist_ok=True)

    sizes = sorted({r["n"] for r in rows})
    colors = {"Sıralı massiv": "#C0392B", "Heap + heş": "#16897B"}
    labels = {"Sıralı massiv": "Sıralı massiv (A)", "Heap + heş": "Heap + heş (B)"}

    def series(field):
        return {sys: [next(r[field] for r in rows if r["n"] == n and r["system"] == sys)
                      for n in sizes] for sys in colors}

    fig, ax = plt.subplots(figsize=(8.6, 5.0), constrained_layout=True)
    width = 0.36
    xs = range(len(sizes))
    for offset, sys in ((-width / 2, "Sıralı massiv"), (width / 2, "Heap + heş")):
        vals = series("register_ms")[sys]
        bars = ax.bar([x + offset for x in xs], vals, width,
                      color=colors[sys], label=labels[sys])
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v * 1.2,
                    f"{v:.0f}", ha="center", fontsize=9)
    ax.set_yscale("log")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"N = {n:,}" for n in sizes])
    ax.set_ylabel("İcra müddəti, ms (loqarifmik)")
    ax.set_title("N müraciətin qeydiyyata alınması — strukturların müqayisəsi")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()
    fig.savefig("results/chart_register.png", dpi=200)
    plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 4.8), constrained_layout=True)
    for ax, field, k, title in ((ax1, "admit_ms", K_ADMIT, "Ən təcili xəstənin qəbulu"),
                                (ax2, "lookup_ms", K_LOOKUP, "FİN üzrə tarixçə axtarışı")):
        for offset, sys in ((-width / 2, "Sıralı massiv"), (width / 2, "Heap + heş")):
            vals = [v / k * 1000 for v in series(field)[sys]]
            bars = ax.bar([x + offset for x in xs], vals, width,
                          color=colors[sys], label=labels[sys] if field == "admit_ms" else None)
            for bar, v in zip(bars, vals):
                ax.text(bar.get_x() + bar.get_width() / 2, v * 1.25,
                        f"{v:.1f}", ha="center", fontsize=8)
        ax.set_yscale("log")
        ax.set_xticks(list(xs))
        ax.set_xticklabels([f"{n:,}" for n in sizes])
        ax.set_xlabel("N")
        ax.set_ylabel("mikrosaniyə (loqarifmik)")
        ax.set_title(title, fontsize=11)
        ax.grid(True, axis="y", alpha=0.3)
    fig.legend(*ax1.get_legend_handles_labels(), loc="upper center",
               ncol=2, bbox_to_anchor=(0.5, 1.06))
    fig.savefig("results/chart_operations.png", dpi=200)
    plt.close(fig)
    print("Yazıldı: results/chart_register.png, results/chart_operations.png")


def demo():
    print("\n--- Demo: qəbul şöbəsinin bir günü ---")
    system = HeapHashSystem()
    day = [("FIN0010", 4), ("FIN0002", 9), ("FIN0010", 6), ("FIN0003", 2),
           ("FIN0004", 10), ("FIN0005", 5), ("FIN0010", 9), ("FIN0006", 1),
           ("FIN0007", 7), ("FIN0008", 8)]
    for seq, (fin, urg) in enumerate(day, start=1):
        system.register(fin, urg, seq)
    print("Növbədə müraciət sayı:", len(system))
    for _ in range(3):
        req = system.admit()
        print(f"Qəbul edildi: {req.fin} (təcililik {req.urgency})")
    history = system.find_history("FIN0010")
    print("FIN0010-un tarixçəsi (3 müraciət):",
          [(r.urgency, r.seq) for r in history])
    print("Növbədə qalan:", len(system))


def main():
    parser = argparse.ArgumentParser(description="Təcili yardım prioritet sistemi")
    parser.add_argument("--benchmark", action="store_true",
                        help="N = 1 000 / 10 000 / 100 000 benchmark icra et")
    parser.add_argument("--tests-only", action="store_true",
                        help="yalnız test dəstini işə sal")
    args = parser.parse_args()

    ok = run_tests()
    if not ok:
        raise SystemExit("Testlər keçmədi — davam edilə bilməz.")
    if args.benchmark:
        run_benchmark()
    elif not args.tests_only:
        demo()


if __name__ == "__main__":
    main()
