import random
import time

from open_addressing import LINEAR, QUADRATIC, OpenAddressingHash

SIZES = [1_000, 10_000, 50_000]
REPEAT = 3
SEED = 42


def make_ips(n, seed):
    rng = random.Random(seed)
    seen = set()
    while len(seen) < n:
        seen.add("%d.%d.%d.%d" % tuple(rng.randint(0, 255) for _ in range(4)))
    ips = list(seen)
    rng.shuffle(ips)
    return ips


def build(mode, ips):
    h = OpenAddressingHash(mode, 11)
    for ip in ips:
        h.insert(ip)
    return h


def timed(func):
    t0 = time.perf_counter()
    func()
    return time.perf_counter() - t0


def best_of(func, repeat=REPEAT):
    return min(timed(func) for _ in range(repeat))


def avg_probes(h, keys):
    out = []
    for k in keys:
        h.contains(k, out)
    return sum(out) / len(out)


def fmt(s):
    if s < 1e-3:
        return f"{s * 1e6:8.1f} µs"
    if s < 1:
        return f"{s * 1e3:8.1f} ms"
    return f"{s:8.2f} s "


def main():
    names = {LINEAR: "LINEAR", QUADRATIC: "QUADRATIC"}
    print(f"OpenAddressingHash benchmark (ən yaxşı nəticə, {REPEAT} təkrar)\n")

    header = (f"{'N':>7} {'rejim':<10}| {'insert':>11} | {'contains hit':>12} | "
              f"{'contains miss':>13} | {'remove':>11} | {'cədvəl':>7} | {'LF':>5} | "
              f"{'probe hit':>9} | {'probe miss':>10} | {'klaster':>7}")
    print(header)
    print("-" * len(header))

    for n in SIZES:
        ips = make_ips(n * 2, SEED)
        present, absent = ips[:n], ips[n:]
        sample_hit = present[:2000]
        sample_miss = absent[:2000]

        for mode in (LINEAR, QUADRATIC):
            t_insert = best_of(lambda: build(mode, present))

            h = build(mode, present)
            t_hit = best_of(lambda: [h.contains(k) for k in sample_hit]) / len(sample_hit)
            t_miss = best_of(lambda: [h.contains(k) for k in sample_miss]) / len(sample_miss)

            p_hit = avg_probes(h, sample_hit)
            p_miss = avg_probes(h, sample_miss)
            cluster = h.max_cluster()

            def do_remove():
                hh = build(mode, present)
                t0 = time.perf_counter()
                for k in present:
                    hh.remove(k)
                return time.perf_counter() - t0

            t_remove = min(do_remove() for _ in range(REPEAT))

            print(f"{n:>7} {names[mode]:<10}| {fmt(t_insert):>11} | {fmt(t_hit):>12} | "
                  f"{fmt(t_miss):>13} | {fmt(t_remove):>11} | {h.table_size():>7} | "
                  f"{h.load_factor():>5.2f} | {p_hit:>9.2f} | {p_miss:>10.2f} | {cluster:>7}")
        print()

    print("Qeyd:")
    print(" - insert/remove: bütün N açar üçün ümumi vaxt; contains: bir çağırışın orta vaxtı.")
    print(" - probe hit/miss: orta yoxlama sayı; klaster: ən uzun ardıcıl dolu xanalar.")
    print(" - Load factor 0.5-dən keçəndə cədvəl 2 dəfə böyüdülür (rehash), ona görə LF <= 0.5.")


if __name__ == "__main__":
    main()
