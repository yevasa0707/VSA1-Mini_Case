import time
import csv
import os
from statistics import mean

from playlist import Playlist


def measure(operation, repeats=3):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        operation()
        times.append(time.perf_counter() - start)
    return mean(times)


def build_playlist(size):
    pl = Playlist()
    for i in range(size):
        pl.addSong(i, f"Song{i}", f"Artist{i % 100}", "3:30")
    return pl


def benchmark():
    sizes = [100, 1000, 5000, 10000]
    repeats = 3
    results = []

    for size in sizes:
        print(f"Benchmark: {size} mahnı")

        results.append({
            "size": size,
            "operation": "add_songs",
            "time_seconds": measure(lambda: build_playlist(size), repeats)
        })

        pl = build_playlist(size)
        middle_id = size // 2

        results.append({
            "size": size,
            "operation": "search_song",
            "time_seconds": measure(lambda: pl.searchSong(middle_id), repeats)
        })

        results.append({
            "size": size,
            "operation": "delete_song",
            "time_seconds": measure(
                lambda: build_playlist(size).deleteSong(middle_id), repeats
            )
        })

        results.append({
            "size": size,
            "operation": "count_songs",
            "time_seconds": measure(lambda: pl.countSongs(), repeats)
        })

        results.append({
            "size": size,
            "operation": "display_playlist",
            "time_seconds": measure(lambda: pl.displayPlaylist(), repeats)
        })

        play_pl = build_playlist(size)
        results.append({
            "size": size,
            "operation": "play_next_song",
            "time_seconds": measure(lambda: play_pl.playNextSong(), repeats)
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
