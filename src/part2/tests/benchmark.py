import random
import time

from src.part2.main import MinHeap, SortedArrayQueue, HeapEmergencySystem, Request


def create_requests(size):
    random.seed(42)
    requests = []

    for i in range(size):
        severity = random.randint(1, 10)
        requests.append(Request("FIN" + str(i), severity, i))

    return requests


def benchmark_heap(requests):
    heap = MinHeap(key=Request.priority)

    start = time.perf_counter()
    for request in requests:
        heap.push(request)
    add_time = time.perf_counter() - start

    start = time.perf_counter()
    while not heap.is_empty():
        heap.pop()
    remove_time = time.perf_counter() - start

    return add_time, remove_time


def benchmark_sorted_queue(requests):
    queue = SortedArrayQueue()

    start = time.perf_counter()
    for request in requests:
        queue.push(request)
    add_time = time.perf_counter() - start

    start = time.perf_counter()
    while not queue.is_empty():
        queue.pop()
    remove_time = time.perf_counter() - start

    return add_time, remove_time


def benchmark_emergency_system(size):
    system = HeapEmergencySystem()
    random.seed(42)
    requests = []

    for i in range(size):
        requests.append(("FIN" + str(i), random.randint(1, 10)))

    start = time.perf_counter()
    for fin, severity in requests:
        system.register(fin, severity)
    register_time = time.perf_counter() - start

    start = time.perf_counter()
    while system.pending_count() > 0:
        system.serve_next()
    serve_time = time.perf_counter() - start

    return register_time, serve_time


def to_ms(seconds):
    return seconds * 1000


if __name__ == "__main__":
    sizes = [100, 500, 1000, 2000, 5000]

    print("MINHEAP və SORTED ARRAY BENCHMARK")
    print("Vaxtlar millisekundla (ms) göstərilir")
    print("-" * 75)
    print("Say | Heap əlavə | Heap çıxar | Sorted əlavə | Sorted çıxar")
    print("-" * 75)

    for size in sizes:
        requests = create_requests(size)

        heap_add, heap_remove = benchmark_heap(requests)
        sorted_add, sorted_remove = benchmark_sorted_queue(requests)

        print(
            size, "|",
            round(to_ms(heap_add), 3), "|",
            round(to_ms(heap_remove), 3), "|",
            round(to_ms(sorted_add), 3), "|",
            round(to_ms(sorted_remove), 3)
        )

    print()
    print("HEAP EMERGENCY SYSTEM BENCHMARK")
    print("-" * 40)
    print("Say | Qeydiyyat (ms) | Xidmət (ms)")
    print("-" * 40)

    for size in sizes:
        register_time, serve_time = benchmark_emergency_system(size)

        print(
            size, "|",
            round(to_ms(register_time), 3), "|",
            round(to_ms(serve_time), 3)
        )
