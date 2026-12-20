import random
import unittest

from main import (
    EmergencyRequest,
    LinearHashTable,
    SortedArraySystem,
    HeapHashSystem,
    TriageMaxHeap,
)


def create_systems():
    return SortedArraySystem(), HeapHashSystem()


class EmergencySystemTests(unittest.TestCase):
    def test_empty_admit_returns_none(self):
        for system in create_systems():
            self.assertIsNone(system.admit())

    def test_single_request_register_and_admit(self):
        for system in create_systems():
            request = system.register("1ABC234", 5, seq=1)
            admitted = system.admit()
            self.assertIs(admitted, request)
            self.assertEqual(admitted.fin, "1ABC234")
            self.assertIsNone(system.admit())

    def test_invalid_fin_and_urgency_rejected(self):
        invalid_urgencies = [0, -1, 11, 2.5, "five", None]
        for system in create_systems():
            for urgency in invalid_urgencies:
                with self.subTest(system=type(system).__name__, urgency=urgency):
                    with self.assertRaises(ValueError):
                        system.register("ABC1234", urgency, seq=1)
            with self.assertRaises(ValueError):
                system.register("", 5, seq=1)

    def test_highest_urgency_is_admitted_first(self):
        for system in create_systems():
            system.register("AAA0001", 3, 1)
            system.register("BBB0002", 10, 2)
            system.register("CCC0003", 7, 3)
            self.assertEqual(
                [system.admit().urgency for _ in range(3)],
                [10, 7, 3],
            )

    def test_same_urgency_is_fifo(self):
        for system in create_systems():
            for i in range(5):
                system.register(f"FIN{i:04d}", 4, seq=i)
            self.assertEqual(
                [system.admit().fin for _ in range(5)],
                [f"FIN{i:04d}" for i in range(5)],
            )

    def test_history_keeps_duplicate_fin_requests(self):
        for system in create_systems():
            system.register("DUP0007", 5, 1)
            system.register("DUP0007", 8, 2)
            system.register("DUP0007", 2, 3)
            self.assertEqual(
                [r.urgency for r in system.find_history("DUP0007")],
                [5, 8, 2],
            )
            self.assertEqual(system.find_history("UNKNOWN"), [])

    def test_history_survives_admission(self):
        for system in create_systems():
            system.register("KEEP001", 9, 1)
            system.register("KEEP001", 3, 2)
            system.admit()
            self.assertEqual(
                [r.urgency for r in system.find_history("KEEP001")],
                [9, 3],
            )

    def test_systems_produce_same_admission_order(self):
        rng = random.Random(42)
        a, b = create_systems()
        for seq in range(300):
            fin = f"F{rng.randint(0, 50):03d}"
            urgency = rng.randint(1, 10)
            a.register(fin, urgency, seq)
            b.register(fin, urgency, seq)

        while len(a):
            x, y = a.admit(), b.admit()
            self.assertEqual((x.fin, x.urgency, x.seq),
                             (y.fin, y.urgency, y.seq))
        self.assertEqual(len(b), 0)

    def test_randomized_operations_and_history_agreement(self):
        rng = random.Random(2026)
        a, b = create_systems()
        fins = [f"F{i:03d}" for i in range(40)]

        for seq in range(500):
            if rng.random() < 0.65:
                fin = rng.choice(fins)
                urgency = rng.randint(1, 10)
                a.register(fin, urgency, seq)
                b.register(fin, urgency, seq)
            elif len(a):
                x, y = a.admit(), b.admit()
                self.assertEqual((x.fin, x.urgency, x.seq),
                                 (y.fin, y.urgency, y.seq))
            else:
                fin = rng.choice(fins)
                self.assertEqual(
                    [r.seq for r in a.find_history(fin)],
                    [r.seq for r in b.find_history(fin)],
                )

        while len(a):
            x, y = a.admit(), b.admit()
            self.assertEqual((x.fin, x.urgency, x.seq),
                             (y.fin, y.urgency, y.seq))

        for fin in fins:
            self.assertEqual(
                [r.seq for r in a.find_history(fin)],
                [r.seq for r in b.find_history(fin)],
            )


class HashTableTests(unittest.TestCase):
    def test_put_get_and_missing_key(self):
        table = LinearHashTable(initial_capacity=16)
        for i in range(500):
            table.put(f"KEY{i:04d}", i * 2)
        for i in range(500):
            self.assertEqual(table.get(f"KEY{i:04d}"), i * 2)
        self.assertIsNone(table.get("NOTFOUND"))
        self.assertEqual(len(table), 500)

    def test_update_existing_key_does_not_increase_size(self):
        table = LinearHashTable(initial_capacity=8)
        table.put("A", 1)
        table.put("A", 2)
        self.assertEqual(table.get("A"), 2)
        self.assertEqual(len(table), 1)

    def test_resize_preserves_items(self):
        table = LinearHashTable(initial_capacity=8)
        for i in range(3000):
            table.put(f"K{i:05d}", i)
        self.assertGreater(table.capacity, 8)
        self.assertEqual(len(table), 3000)
        for i in (0, 1, 500, 2999):
            self.assertEqual(table.get(f"K{i:05d}"), i)


class HeapTests(unittest.TestCase):
    def test_max_heap_returns_largest_priority(self):
        heap = TriageMaxHeap()
        values = [(3, -1, "a"), (10, -2, "b"), (7, -3, "c")]
        for item in values:
            heap.push(item)
        self.assertEqual(heap.peek(), (10, -2, "b"))
        self.assertEqual(heap.pop(), (10, -2, "b"))

    def test_empty_heap(self):
        heap = TriageMaxHeap()
        self.assertIsNone(heap.peek())
        self.assertIsNone(heap.pop())


if __name__ == "__main__":
    unittest.main(verbosity=2)
