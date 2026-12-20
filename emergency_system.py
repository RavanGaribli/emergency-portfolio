"""II Hissə, Variant A: Şəhər Təcili Yardım və Prioritet İdarəetmə Sistemi.

İki fərqli kombinasiya (heapq və sort() istifadə olunmur):
  1. HeapHashEmergencySystem   - Binary Max-Heap + Open Addressing Hash Table
  2. SortedArrayEmergencySystem - Sıralı massiv (insert/pop) + xətti axtarış

Prioritet qaydası:
  1) Daha yüksək severity (1-10) əvvəl xidmət olunur.
  2) Eyni severity-də daha erkən arrival_time üstündür.
  3) Hər ikisi eyni olarsa, əvvəl daxil olan (seq kiçik) üstündür.
"""

from dataclasses import dataclass
import math

WAITING = "gözləyir"
ADMITTED = "qəbul olunub"


@dataclass
class Request:
    """Tək təcili müraciət."""

    fin: str
    severity: int
    arrival_time: float
    seq: int = 0              # Daxil olma sıra nömrəsi (tie-breaker)
    status: str = WAITING

    def __post_init__(self):
        # FİN yoxlanışı
        if not isinstance(self.fin, str) or not self.fin.strip():
            raise ValueError("fin boş olmayan string olmalıdır")
        # severity: bool int-in alt tipidir, ona görə ayrıca rədd edirik
        if isinstance(self.severity, bool) or \
                not isinstance(self.severity, int):
            raise ValueError("severity tam ədəd (int) olmalıdır")
        if not 1 <= self.severity <= 10:
            raise ValueError("severity 1 ilə 10 arasında olmalıdır")
        # arrival_time yoxlanışı
        if isinstance(self.arrival_time, bool) or \
                not isinstance(self.arrival_time, (int, float)):
            raise ValueError("arrival_time ədəd olmalıdır")
        if not math.isfinite(self.arrival_time):
            raise ValueError("arrival_time sonlu ədəd olmalıdır")
        self.arrival_time = float(self.arrival_time)

    def outranks(self, other):
        """Bu müraciət `other`-dən daha əvvəl xidmət almalıdırsa True."""
        if self.severity != other.severity:
            return self.severity > other.severity
        if self.arrival_time != other.arrival_time:
            return self.arrival_time < other.arrival_time
        return self.seq < other.seq


class BinaryMaxHeap:
    """Sıfırdan yazılmış Binary Max-Heap (massiv üzərində).

    "Ən böyük" element Request.outranks qaydası ilə müəyyən olunur.
    """

    def __init__(self):
        self._data = []

    def __len__(self):
        return len(self._data)

    def push(self, item):
        """Əlavə et. O(log n), Ω(1), orta halda O(1)-ə yaxın."""
        self._data.append(item)
        self._sift_up(len(self._data) - 1)

    def peek(self):
        """Kökü qaytar. O(1)."""
        if not self._data:
            raise IndexError("peek boş heap-dən edilə bilməz")
        return self._data[0]

    def pop(self):
        """Kökü çıxar. O(log n), Ω(1), tipik Θ(log n)."""
        if not self._data:
            raise IndexError("pop boş heap-dən edilə bilməz")
        top = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return top

    def _sift_up(self, i):
        data = self._data
        while i > 0:
            parent = (i - 1) // 2
            if data[i].outranks(data[parent]):
                data[i], data[parent] = data[parent], data[i]
                i = parent
            else:
                break

    def _sift_down(self, i):
        data = self._data
        n = len(data)
        while True:
            left = 2 * i + 1
            right = left + 1
            best = i
            if left < n and data[left].outranks(data[best]):
                best = left
            if right < n and data[right].outranks(data[best]):
                best = right
            if best == i:
                break
            data[i], data[best] = data[best], data[i]
            i = best


class OpenAddressingHashTable:
    """Açıq ünvanlama (linear probing) ilə hash cədvəli.

    Açar: FİN (str). Dəyər: həmin FİN-in müraciətlər siyahısı (tarixçə).
    Silmə əməliyyatı olmadığı üçün tombstone lazım deyil.
    Yük əmsalı 0.5-i keçəndə cədvəl 2 dəfə böyüdülür (rehash).
    """

    _MAX_LOAD = 0.5

    def __init__(self, capacity=16):
        self._capacity = capacity
        self._keys = [None] * capacity
        self._values = [None] * capacity
        self._size = 0          # Fərqli açarların sayı

    def __len__(self):
        return self._size

    @staticmethod
    def _hash(key):
        """djb2 hash funksiyası (32 bit)."""
        h = 5381
        for ch in key:
            h = ((h << 5) + h + ord(ch)) & 0xFFFFFFFF
        return h

    def _find_slot(self, key):
        """Açarın yerini və ya ilk boş yeri tapır (linear probing)."""
        idx = self._hash(key) % self._capacity
        while self._keys[idx] is not None and self._keys[idx] != key:
            idx = (idx + 1) % self._capacity
        return idx

    def append(self, key, item):
        """Açarın siyahısına element əlavə et.

        Orta: O(1) amortizə. Ən pis: O(n) (toqquşma/rehash).
        """
        idx = self._find_slot(key)
        if self._keys[idx] is None:                 # Yeni açar
            if (self._size + 1) / self._capacity > self._MAX_LOAD:
                self._resize()
                idx = self._find_slot(key)
            self._keys[idx] = key
            self._values[idx] = []
            self._size += 1
        self._values[idx].append(item)

    def get(self, key):
        """Açarın siyahısının surətini qaytarır (yoxdursa boş siyahı).

        Orta: O(1 + k), k = həmin FİN-in müraciət sayı. Ən pis: O(n).
        """
        idx = self._find_slot(key)
        if self._keys[idx] is None:
            return []
        return list(self._values[idx])

    def _resize(self):
        old_keys, old_values = self._keys, self._values
        self._capacity *= 2
        self._keys = [None] * self._capacity
        self._values = [None] * self._capacity
        for key, value in zip(old_keys, old_values):
            if key is not None:
                idx = self._find_slot(key)
                self._keys[idx] = key
                self._values[idx] = value


class BaseEmergencySystem:
    """Hər iki sistem üçün ümumi interfeys və sıra nömrəsi sayğacı."""

    def __init__(self):
        self._counter = 0

    def _new_request(self, fin, severity, arrival_time):
        # Yoxlanış uğursuz olarsa sayğac artmır
        request = Request(fin, severity, arrival_time, seq=self._counter)
        self._counter += 1
        return request

    def is_empty(self):
        return len(self) == 0


class HeapHashEmergencySystem(BaseEmergencySystem):
    """Kombinasiya 1: Max-Heap (prioritet) + Hash Table (tarixçə).

    submit:          O(log n)  (heap push + hash append)
    admit_next:      O(log n)
    history_by_fin:  O(1 + k) orta, O(n) ən pis
    Yaddaş:          Θ(n) heap + Θ(n) hash (yük əmsalı ≤ 0.5)
    """

    def __init__(self):
        super().__init__()
        self._heap = BinaryMaxHeap()
        self._history = OpenAddressingHashTable()

    def __len__(self):
        """Gözləyən müraciətlərin sayı."""
        return len(self._heap)

    def submit(self, fin, severity, arrival_time):
        """Yeni müraciəti qeydə al."""
        request = self._new_request(fin, severity, arrival_time)
        self._heap.push(request)
        self._history.append(request.fin, request)
        return request

    def peek_next(self):
        """Növbəti xəstəni çıxarmadan göstər."""
        return self._heap.peek()

    def admit_next(self):
        """Ən yüksək prioritetli xəstəni qəbul et."""
        request = self._heap.pop()
        request.status = ADMITTED
        return request

    def history_by_fin(self, fin):
        """FİN üzrə bütün müraciətlər (daxil olma ardıcıllığı ilə)."""
        return self._history.get(fin)


class SortedArrayEmergencySystem(BaseEmergencySystem):
    """Kombinasiya 2: Sıralı massiv + xətti axtarış.

    Massiv artan prioritetlə saxlanılır: ən yüksək prioritet SONDADIR,
    ona görə pop() O(1)-dir. Daxil etmə yeri ikili axtarışla tapılır,
    lakin list.insert elementləri sürüşdürür (O(n)).

    submit:          O(n)  (ikili axtarış O(log n) + sürüşdürmə O(n))
    admit_next:      O(1)
    history_by_fin:  Θ(n)  (xətti axtarış)
    Yaddaş:          Θ(n)
    """

    def __init__(self):
        super().__init__()
        self._queue = []      # Gözləyənlər (artan prioritet)
        self._log = []        # Bütün müraciətlər (tarixçə üçün)

    def __len__(self):
        return len(self._queue)

    def _insert_position(self, request):
        """Yeni elementin massivdəki yerini ikili axtarışla tapır."""
        lo, hi = 0, len(self._queue)
        while lo < hi:
            mid = (lo + hi) // 2
            if self._queue[mid].outranks(request):
                hi = mid
            else:
                lo = mid + 1
        return lo

    def submit(self, fin, severity, arrival_time):
        """Yeni müraciəti sıralı massivə yerləşdir."""
        request = self._new_request(fin, severity, arrival_time)
        self._queue.insert(self._insert_position(request), request)
        self._log.append(request)
        return request

    def peek_next(self):
        """Növbəti xəstəni çıxarmadan göstər."""
        if not self._queue:
            raise IndexError("peek boş sistemdən edilə bilməz")
        return self._queue[-1]

    def admit_next(self):
        """Ən yüksək prioritetli xəstəni (massivin sonu) qəbul et."""
        if not self._queue:
            raise IndexError("admit_next boş sistemdən edilə bilməz")
        request = self._queue.pop()
        request.status = ADMITTED
        return request

    def history_by_fin(self, fin):
        """Xətti axtarışla FİN üzrə tarixçə."""
        result = []
        for request in self._log:
            if request.fin == fin:
                result.append(request)
        return result