"""Edge-case testləri: DoublyLinkedQueue və hər iki təcili yardım sistemi.

İşə salmaq üçün:  python tests_edge_cases.py
"""

import random
import unittest

from emergency_system import (ADMITTED, HeapHashEmergencySystem,
                              SortedArrayEmergencySystem)
from linear_queue import DoublyLinkedQueue


# --------------------------------------------------------------------------
# DoublyLinkedQueue testləri
# --------------------------------------------------------------------------
class TestDoublyLinkedQueueEdgeCases(unittest.TestCase):

    def test_1_empty_structure(self):
        q = DoublyLinkedQueue()
        self.assertTrue(q.is_empty())
        self.assertEqual(len(q), 0)
        with self.assertRaises(IndexError):
            q.dequeue()
        with self.assertRaises(IndexError):
            q.peek()

    def test_2_single_element(self):
        q = DoublyLinkedQueue()
        q.enqueue("A")
        self.assertEqual(q.peek(), "A")
        self.assertEqual(len(q), 1)
        self.assertEqual(q.dequeue(), "A")
        self.assertTrue(q.is_empty())
        q.enqueue("B")                      # Boşaldıqdan sonra yenidən işləyir
        self.assertEqual(q.dequeue(), "B")

    def test_3_duplicate_keys(self):
        q = DoublyLinkedQueue()
        for _ in range(3):
            q.enqueue("1234567")
        self.assertEqual(len(q), 3)
        self.assertEqual([q.dequeue() for _ in range(3)], ["1234567"] * 3)

    def test_4_zero_and_falsy_boundary_values(self):
        q = DoublyLinkedQueue()
        q.enqueue(0)
        self.assertFalse(q.is_empty())      # 0 mövcud elementdir
        q.enqueue(None)
        q.enqueue("")
        self.assertEqual(q.dequeue(), 0)
        self.assertIsNone(q.dequeue())
        self.assertEqual(q.dequeue(), "")
        self.assertTrue(q.is_empty())

    def test_5_already_sorted_input(self):
        q = DoublyLinkedQueue()
        for value in range(1, 11):
            q.enqueue(value)
        self.assertEqual([q.dequeue() for _ in range(10)],
                         list(range(1, 11)))

    def test_6_reverse_sorted_input(self):
        q = DoublyLinkedQueue()
        for value in range(10, 0, -1):
            q.enqueue(value)
        self.assertEqual([q.dequeue() for _ in range(10)],
                         list(range(10, 0, -1)))

    def test_7_interleaved_and_large(self):
        q = DoublyLinkedQueue()
        for i in range(10000):
            q.enqueue(i)
        for i in range(5000):
            self.assertEqual(q.dequeue(), i)
        self.assertEqual(len(q), 5000)
        self.assertEqual(list(q)[:3], [5000, 5001, 5002])


# --------------------------------------------------------------------------
# Təcili yardım sistemləri (hər iki sistem eyni testlərdən keçməlidir)
# --------------------------------------------------------------------------
class EmergencyEdgeCases:
    """Ortaq test kolleksiyası (mixin); system_class alt sinifdə verilir."""

    system_class = None

    def setUp(self):
        self.system = self.system_class()

    def _drain(self):
        """Bütün müraciətləri prioritet ardıcıllığı ilə çıxarır."""
        order = []
        while not self.system.is_empty():
            order.append(self.system.admit_next())
        return order

    def test_1_empty_structure(self):
        self.assertTrue(self.system.is_empty())
        self.assertEqual(len(self.system), 0)
        with self.assertRaises(IndexError):
            self.system.admit_next()
        with self.assertRaises(IndexError):
            self.system.peek_next()
        self.assertEqual(self.system.history_by_fin("NOFIN01"), [])

    def test_2_single_element(self):
        self.system.submit("AAA0001", 5, 10.0)
        self.assertEqual(self.system.peek_next().fin, "AAA0001")
        self.assertEqual(len(self.system), 1)
        request = self.system.admit_next()
        self.assertEqual(request.status, ADMITTED)
        self.assertTrue(self.system.is_empty())
        history = self.system.history_by_fin("AAA0001")
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].status, ADMITTED)

    def test_3_duplicate_fin_different_requests(self):
        self.system.submit("AAA1111", 3, 1.0)
        self.system.submit("AAA1111", 9, 2.0)
        self.system.submit("AAA1111", 3, 0.5)
        self.system.submit("BBB2222", 5, 3.0)
        history = self.system.history_by_fin("AAA1111")
        self.assertEqual([r.severity for r in history], [3, 9, 3])
        self.assertEqual(len(self.system.history_by_fin("BBB2222")), 1)
        # Qaytarılan siyahını dəyişmək daxili tarixçəyə təsir etməməlidir
        history.clear()
        self.assertEqual(len(self.system.history_by_fin("AAA1111")), 3)
        order = [(r.fin, r.severity, r.arrival_time)
                 for r in self._drain()]
        self.assertEqual(order, [("AAA1111", 9, 2.0), ("BBB2222", 5, 3.0),
                                 ("AAA1111", 3, 0.5), ("AAA1111", 3, 1.0)])
        # Qəbuldan sonra da tarixçə qorunur
        self.assertEqual(len(self.system.history_by_fin("AAA1111")), 3)

    def test_4a_invalid_boundary_severity(self):
        bad_values = [0, 11, -1, 5.0, True, "7", None]
        for bad in bad_values:
            with self.assertRaises(ValueError):
                self.system.submit("AAA0001", bad, 1.0)
        with self.assertRaises(ValueError):
            self.system.submit("", 5, 1.0)
        with self.assertRaises(ValueError):
            self.system.submit("AAA0001", 5, float("nan"))
        self.assertEqual(len(self.system), 0)

    def test_4b_valid_boundaries_and_zero_time(self):
        self.system.submit("LOW0001", 1, 0.0)
        self.system.submit("HIGH001", 10, 0.0)
        order = [r.fin for r in self._drain()]
        self.assertEqual(order, ["HIGH001", "LOW0001"])

    def test_4c_same_severity_earlier_time_wins(self):
        self.system.submit("LATE001", 5, 200.0)
        self.system.submit("EARLY01", 5, 100.0)
        self.assertEqual([r.fin for r in self._drain()],
                         ["EARLY01", "LATE001"])

    def test_4d_same_severity_and_time_is_fifo(self):
        for fin in ("FIRST01", "SECOND1", "THIRD01"):
            self.system.submit(fin, 5, 100.0)
        self.assertEqual([r.fin for r in self._drain()],
                         ["FIRST01", "SECOND1", "THIRD01"])

    def test_5_already_sorted_input(self):
        # Giriş artıq prioritet sırasındadır: 10, 9, ..., 1
        for i, severity in enumerate(range(10, 0, -1)):
            self.system.submit(f"FIN{i:04d}", severity, float(i))
        self.assertEqual([r.severity for r in self._drain()],
                         list(range(10, 0, -1)))

    def test_6_reverse_sorted_input(self):
        # Giriş ən pis sıradadır: 1, 2, ..., 10
        for i, severity in enumerate(range(1, 11)):
            self.system.submit(f"FIN{i:04d}", severity, float(i))
        self.assertEqual([r.severity for r in self._drain()],
                         list(range(10, 0, -1)))

    def test_7_random_matches_reference_order(self):
        rng = random.Random(7)
        data = [(f"F{rng.randrange(30):06d}", rng.randint(1, 10),
                 float(rng.randint(0, 20))) for _ in range(500)]
        for fin, severity, arrival in data:
            self.system.submit(fin, severity, arrival)
        indexed = list(enumerate(data))
        expected = sorted(indexed,
                          key=lambda p: (-p[1][1], p[1][2], p[0]))
        actual = self._drain()
        self.assertEqual([r.seq for r in actual],
                         [index for index, _ in expected])


class TestHeapHashSystem(EmergencyEdgeCases, unittest.TestCase):
    system_class = HeapHashEmergencySystem


class TestSortedArraySystem(EmergencyEdgeCases, unittest.TestCase):
    system_class = SortedArrayEmergencySystem


if __name__ == "__main__":
    unittest.main(verbosity=2)