"""I Hissə: Sıfırdan yazılmış İkitərəfli Əlaqəli Siyahı əsaslı Növbə (FIFO).

Heç bir hazır kitabxana (collections.deque və s.) istifadə olunmur.
Elementlər quyruğa (tail) əlavə olunur, başdan (head) çıxarılır.
"""


class _Node:
    """Növbənin daxili düyünü (əvvəlki və sonrakı göstəricilərlə)."""

    __slots__ = ("value", "prev", "next")

    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class DoublyLinkedQueue:
    """İkitərəfli əlaqəli siyahı üzərində FIFO növbə.

    Yaddaş: ümumi Θ(n), hər əməliyyat üçün əlavə yaddaş O(1).
    """

    def __init__(self):
        self._head = None   # Ən köhnə element (dequeue buradan)
        self._tail = None   # Ən yeni element (enqueue buraya)
        self._size = 0

    def enqueue(self, value):
        """Elementi növbənin sonuna əlavə edir.

        Zaman mürəkkəbliyi: O(1), Ω(1), Θ(1) (tail göstəricisi var).
        Yaddaş: O(1) əlavə.
        """
        node = _Node(value)
        if self._tail is None:          # Növbə boşdursa
            self._head = node
            self._tail = node
        else:
            node.prev = self._tail
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self):
        """Növbənin əvvəlindəki elementi çıxarıb qaytarır.

        Boş növbədə IndexError qaldırır.
        Zaman mürəkkəbliyi: O(1), Ω(1), Θ(1). Yaddaş: O(1) əlavə.
        """
        if self._head is None:
            raise IndexError("dequeue boş növbədən edilə bilməz")
        node = self._head
        self._head = node.next
        if self._head is None:          # Sonuncu element çıxdı
            self._tail = None
        else:
            self._head.prev = None
        node.next = None                # Köhnə düyünün bağlarını təmizlə
        self._size -= 1
        return node.value

    def peek(self):
        """Çıxarmadan ilk elementi qaytarır (boşdursa IndexError).

        Zaman mürəkkəbliyi: O(1), Ω(1), Θ(1). Yaddaş: O(1).
        """
        if self._head is None:
            raise IndexError("peek boş növbədən edilə bilməz")
        return self._head.value

    def is_empty(self):
        """Növbə boşdursa True qaytarır.

        Zaman mürəkkəbliyi: O(1), Ω(1), Θ(1). Yaddaş: O(1).
        """
        return self._size == 0

    def __len__(self):
        """Elementlərin sayı (ayrıca sayğacda saxlanılır).

        Zaman mürəkkəbliyi: O(1), Ω(1), Θ(1). Yaddaş: O(1).
        """
        return self._size

    def __iter__(self):
        """Başdan sona elementləri gəzir (köməkçi metod).

        Zaman mürəkkəbliyi: O(n), Ω(n), Θ(n). Yaddaş: O(1).
        """
        node = self._head
        while node is not None:
            yield node.value
            node = node.next

    def __repr__(self):
        return "DoublyLinkedQueue([" + ", ".join(map(repr, self)) + "])"