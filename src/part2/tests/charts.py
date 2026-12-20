import matplotlib.pyplot as plt

from src.part2.benchmark import (
    create_requests,
    benchmark_heap,
    benchmark_sorted_queue,
    benchmark_emergency_system,
    to_ms,
)


def collect_data(sizes):
    heap_add = []
    heap_remove = []
    sorted_add = []
    sorted_remove = []
    register_times = []
    serve_times = []

    for size in sizes:
        requests = create_requests(size)

        add_time, remove_time = benchmark_heap(requests)
        heap_add.append(to_ms(add_time))
        heap_remove.append(to_ms(remove_time))

        add_time, remove_time = benchmark_sorted_queue(requests)
        sorted_add.append(to_ms(add_time))
        sorted_remove.append(to_ms(remove_time))

        register_time, serve_time = benchmark_emergency_system(size)
        register_times.append(to_ms(register_time))
        serve_times.append(to_ms(serve_time))

    return (
        heap_add,
        heap_remove,
        sorted_add,
        sorted_remove,
        register_times,
        serve_times,
    )


def draw_queue_chart(sizes, heap_add, heap_remove, sorted_add, sorted_remove):
    plt.figure(figsize=(10, 6))

    plt.plot(sizes, heap_add, marker="o", label="MinHeap - əlavə etmə")
    plt.plot(sizes, heap_remove, marker="o", label="MinHeap - çıxarma")
    plt.plot(sizes, sorted_add, marker="o", label="SortedArrayQueue - əlavə etmə")
    plt.plot(sizes, sorted_remove, marker="o", label="SortedArrayQueue - çıxarma")

    plt.title("MinHeap və SortedArrayQueue Benchmark")
    plt.xlabel("Sorğuların sayı")
    plt.ylabel("Vaxt (ms)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("queue_benchmark_chart.png")
    plt.show()


def draw_system_chart(sizes, register_times, serve_times):
    plt.figure(figsize=(10, 6))

    plt.plot(sizes, register_times, marker="o", label="Qeydiyyat")
    plt.plot(sizes, serve_times, marker="o", label="Xidmət")

    plt.title("HeapEmergencySystem Benchmark")
    plt.xlabel("Sorğuların sayı")
    plt.ylabel("Vaxt (ms)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("emergency_system_chart.png")
    plt.show()


if __name__ == "__main__":
    sizes = [100, 500, 1000, 2000, 5000]

    results = collect_data(sizes)
    heap_add, heap_remove, sorted_add, sorted_remove, register_times, serve_times = results

    draw_queue_chart(sizes, heap_add, heap_remove, sorted_add, sorted_remove)
    draw_system_chart(sizes, register_times, serve_times)

    print("Qrafiklər yaradıldı:")
    print("- queue_benchmark_chart.png")
    print("- emergency_system_chart.png")
