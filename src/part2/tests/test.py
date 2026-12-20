from src.part2.main import MinHeap, SortedArrayQueue, HeapEmergencySystem, Request


def test_empty_queue():
    heap = MinHeap(key=Request.priority)
    queue = SortedArrayQueue()
    system = HeapEmergencySystem()

    assert heap.is_empty()
    assert queue.is_empty()
    assert system.pending_count() == 0
    assert system.history("1ABC234") == []

    try:
        heap.pop()
        assert False
    except IndexError:
        pass

    try:
        queue.pop()
        assert False
    except IndexError:
        pass


def test_single_request():
    system = HeapEmergencySystem()

    system.register("5KLM678", 3)
    assert system.pending_count() == 1

    req = system.serve_next()

    assert req.fin == "5KLM678"
    assert req.severity == 3
    assert system.pending_count() == 0

    hist = system.history("5KLM678")
    assert len(hist) == 1
    assert hist[0][2] is True


def test_priority_order():
    system = HeapEmergencySystem()

    system.register("A1", 3)
    system.register("B2", 9)
    system.register("C3", 5)

    first = system.serve_next()
    second = system.serve_next()
    third = system.serve_next()

    assert first.severity == 9
    assert second.severity == 5
    assert third.severity == 3


def test_same_priority_fifo():
    system = HeapEmergencySystem()

    system.register("A1", 5)
    system.register("B2", 5)
    system.register("C3", 5)

    assert system.serve_next().fin == "A1"
    assert system.serve_next().fin == "B2"
    assert system.serve_next().fin == "C3"


def test_history():
    system = HeapEmergencySystem()

    system.register("1ABC234", 4)
    system.register("1ABC234", 8)
    system.register("1ABC234", 2)

    hist = system.history("1ABC234")

    assert len(hist) == 3
    assert hist[0][0] == 0
    assert hist[1][0] == 1
    assert hist[2][0] == 2

    system.serve_next()

    hist = system.history("1ABC234")
    assert any(rec[2] is True for rec in hist)


def test_pending_count():
    system = HeapEmergencySystem()

    system.register("A1", 2)
    system.register("B2", 7)
    system.register("C3", 4)

    assert system.pending_count() == 3

    system.serve_next()
    assert system.pending_count() == 2

    system.serve_next()
    assert system.pending_count() == 1


def test_heap_and_sorted_queue():
    heap = MinHeap(key=Request.priority)
    queue = SortedArrayQueue()

    requests = [
        Request("A1", 5, 0),
        Request("B2", 9, 1),
        Request("C3", 5, 2),
        Request("D4", 2, 3)
    ]

    for req in requests:
        heap.push(req)
        queue.push(req)

    for i in range(len(requests)):
        a = heap.pop()
        b = queue.pop()

        assert (a.fin, a.severity, a.seq) == (b.fin, b.severity, b.seq)


def test_invalid_severity():
    system = HeapEmergencySystem()

    try:
        system.register("A1", "high")
        assert False
    except TypeError:
        pass


if __name__ == "__main__":
    tests = [
        test_empty_queue,
        test_single_request,
        test_priority_order,
        test_same_priority_fifo,
        test_history,
        test_pending_count,
        test_heap_and_sorted_queue,
        test_invalid_severity
    ]

    passed = 0

    for test in tests:
        test()
        print("PASS:", test.__name__)
        passed += 1

    print("Nəticə:", passed, "/", len(tests), "test keçdi")
