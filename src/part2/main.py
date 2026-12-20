
from src.part1.lab4_hash.hash_table import HashTableChaining


class Request:
    __slots__ = ("fin", "severity", "seq")

    def __init__(self, fin, severity, seq):
        self.fin = fin
        self.severity = severity
        self.seq = seq

    def priority(self):
        return (-self.severity, self.seq)

    def __repr__(self):
        return f"Request({self.fin}, sev={self.severity}, seq={self.seq})"


class MinHeap:
    def __init__(self, key=lambda x: x):
        self._a = []
        self._key = key

    def __len__(self):
        return len(self._a)

    def is_empty(self):
        return len(self._a) == 0

    def peek(self):
        if self.is_empty():
            raise IndexError("Heap boşdur")
        return self._a[0]

    def push(self, item):
        self._a.append(item)
        i = len(self._a) - 1

        while i > 0:
            parent = (i - 1) // 2

            if self._key(self._a[parent]) <= self._key(item):
                break

            self._a[i] = self._a[parent]
            i = parent

        self._a[i] = item

    def pop(self):
        if self.is_empty():
            raise IndexError("Heap boşdur")

        result = self._a[0]
        last = self._a.pop()

        if self._a:
            self._a[0] = last
            self._sift_down(0)

        return result

    def _sift_down(self, i):
        n = len(self._a)

        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            smallest = i

            if left < n and self._key(self._a[left]) < self._key(self._a[smallest]):
                smallest = left

            if right < n and self._key(self._a[right]) < self._key(self._a[smallest]):
                smallest = right

            if smallest == i:
                break

            self._a[i], self._a[smallest] = self._a[smallest], self._a[i]
            i = smallest


class SortedArrayQueue:
    def __init__(self):
        self._a = []

    def __len__(self):
        return len(self._a)

    def is_empty(self):
        return len(self._a) == 0

    def _upper_bound_desc(self, p):
        left = 0
        right = len(self._a)

        while left < right:
            mid = (left + right) // 2

            if self._a[mid][0] > p:
                left = mid + 1
            else:
                right = mid

        return left

    def push(self, req):
        p = req.priority()
        index = self._upper_bound_desc(p)
        self._a.insert(index, (p, req))

    def pop(self):
        if self.is_empty():
            raise IndexError("Növbə boşdur")

        return self._a.pop()[1]


class HeapEmergencySystem:
    def __init__(self):
        self._queue = MinHeap(key=Request.priority)
        self._history = HashTableChaining(64)
        self._pending = 0
        self._next_seq = 0

    def register(self, fin, severity):
        if not isinstance(severity, int):
            raise TypeError("Təcililik tam ədəd olmalıdır")

        seq = self._next_seq
        self._next_seq += 1

        rec = [seq, severity, False]
        req = Request(fin, severity, seq)

        self._queue.push(req)

        history = self._history.get(fin)

        if history is None:
            self._history.put(fin, [rec])
        else:
            history.append(rec)

        self._pending += 1

        return seq

    def serve_next(self):
        req = self._queue.pop()
        self._pending -= 1

        history = self._history.get(req.fin)

        for rec in reversed(history):
            if not rec[2]:
                rec[2] = True
                break

        return req

    def history(self, fin):
        return list(self._history.get(fin) or [])

    def pending_count(self):
        return self._pending


if __name__ == "__main__":
    system = HeapEmergencySystem()

    system.register("1ABC234", 5)
    system.register("7XYZ901", 9)
    system.register("1ABC234", 5)

    first = system.serve_next()
    assert (first.fin, first.severity) == ("7XYZ901", 9)

    second = system.serve_next()
    assert (second.fin, second.seq) == ("1ABC234", 0)

    assert system.pending_count() == 1
    assert len(system.history("1ABC234")) == 2

    print("Variant A: HeapEmergencySystem - ilkin yoxlamalar keçdi")
