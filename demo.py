

from emergency_system import HeapHashEmergencySystem

MENU = """
==== Təcili Yardım Sistemi ====
1 - Yeni xəstə əlavə et
2 - Növbəti (ən təcili) xəstəni qəbul et
3 - Növbədə kimin birinci olduğunu göstər
4 - FİN üzrə tarixçə
0 - Çıxış
"""


def read_severity():
    """Ağırlıq dərəcəsini (1-10) oxuyur."""
    raw = input("Ağırlıq (1-10, 10 ən təcili): ").strip()
    return int(raw)


def add_patient(system, counter):
    """Yeni xəstə əlavə edir; vaxt boş buraxılarsa avtomatik artır."""
    fin = input("FİN kodu: ").strip().upper()
    try:
        severity = read_severity()
    except ValueError:
        print("Xəta: ağırlıq tam ədəd olmalıdır (1-10).")
        return counter
    raw_time = input(f"Gəlmə vaxtı (boş buraxsanız {counter}): ").strip()
    try:
        arrival = float(raw_time) if raw_time else float(counter)
    except ValueError:
        print("Xəta: vaxt ədəd olmalıdır.")
        return counter
    try:
        system.submit(fin, severity, arrival)
    except ValueError as error:
        print(f"Xəta: {error}")
        return counter
    print(f"Əlavə olundu: {fin}, ağırlıq={severity}, vaxt={arrival}")
    return counter + 1


def admit(system):
    """Ən təcili xəstəni qəbul edir."""
    if system.is_empty():
        print("Növbə boşdur.")
        return
    r = system.admit_next()
    print(f">>> QƏBUL OLUNDU: {r.fin}  ağırlıq={r.severity}  "
          f"vaxt={r.arrival_time}")
    print(f"    Növbədə qalan: {len(system)}")


def show_next(system):
    """Növbədə birinci olan xəstəni çıxarmadan göstərir."""
    if system.is_empty():
        print("Növbə boşdur.")
        return
    r = system.peek_next()
    print(f"Növbəti: {r.fin}  ağırlıq={r.severity}  vaxt={r.arrival_time}")
    print(f"Növbədə gözləyən: {len(system)}")


def show_history(system):
    """FİN üzrə bütün müraciətləri göstərir."""
    fin = input("FİN kodu: ").strip().upper()
    records = system.history_by_fin(fin)
    if not records:
        print("Bu FİN üzrə müraciət tapılmadı.")
        return
    for r in records:
        print(f"  ağırlıq={r.severity}  vaxt={r.arrival_time}  "
              f"status={r.status}")


def main():
    system = HeapHashEmergencySystem()
    counter = 1
    while True:
        print(MENU)
        choice = input("Seçim: ").strip()
        if choice == "1":
            counter = add_patient(system, counter)
        elif choice == "2":
            admit(system)
        elif choice == "3":
            show_next(system)
        elif choice == "4":
            show_history(system)
        elif choice == "0":
            print("Sağ olun!")
            break
        else:
            print("Yanlış seçim, 0-4 arası yazın.")


if __name__ == "__main__":
    main()
