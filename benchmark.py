"""Benchmark: submit, admit_next və history_by_fin əməliyyatlarının ölçülməsi.

İşə salmaq üçün:  python benchmark.py
Nəticə: terminalda cədvəl + benchmark_chart.png
"""

import random
import time
from dataclasses import dataclass
from pathlib import Path

from emergency_system import HeapHashEmergencySystem, \
    SortedArrayEmergencySystem

SIZES = (1_000, 10_000, 100_000)
HISTORY_QUERIES = 100        # history_by_fin üçün sorğu sayı
PHASE_TIME_LIMIT = 20.0      # Hər mərhələ üçün saniyə limiti
CHECK_EVERY = 256            # Limit neçə əməliyyatdan bir yoxlanılır
SEED = 42

SYSTEMS = {
    "HeapHash": HeapHashEmergencySystem,
    "SortedArray": SortedArrayEmergencySystem,
}


@dataclass
class PhaseResult:
    ms: float            # Ölçülmüş (və ya təxmini) ümumi vaxt, ms
    truncated: bool      # Limit aşıldısa True (nəticə ekstrapolyasiyadır)


def make_data(n, rng):
    """n ədəd (fin, severity, arrival_time) yaradır; FİN-lər təkrarlanır."""
    pool = max(1, n // 5)
    return [(f"{rng.randrange(pool):07X}", rng.randint(1, 10), float(i))
            for i in range(n)]


def run_phase(operation, items, limit=PHASE_TIME_LIMIT):
    """items üzərində operation-u ölçür; limit aşılarsa dayanıb təxmin edir."""
    total = len(items)
    done = 0
    start = time.perf_counter()
    for item in items:
        operation(item)
        done += 1
        if done % CHECK_EVERY == 0 and \
                time.perf_counter() - start > limit:
            break
    elapsed_ms = (time.perf_counter() - start) * 1000
    truncated = done < total
    if truncated:
        elapsed_ms = elapsed_ms * total / done
    return PhaseResult(elapsed_ms, truncated)


def benchmark_system(system_class, data, queries):
    system = system_class()
    submit = run_phase(lambda row: system.submit(*row), data)
    history = run_phase(system.history_by_fin, queries)
    admit_count = len(system)
    admit = run_phase(lambda _: system.admit_next(), range(admit_count))
    return {"submit": submit, "admit_next": admit,
            "history_by_fin": history}


def fmt(result):
    return f"{result.ms:,.2f}" + ("*" if result.truncated else " ")


def print_table(results):
    header = (f"{'N':>9} | {'Sistem':<12} | {'submit (ms)':>14} | "
              f"{'admit_next (ms)':>16} | {'history_by_fin (ms)':>20}")
    print("\n" + header)
    print("-" * len(header))
    for n in SIZES:
        for name in SYSTEMS:
            r = results[name][n]
            print(f"{n:>9,} | {name:<12} | {fmt(r['submit']):>14} | "
                  f"{fmt(r['admit_next']):>16} | "
                  f"{fmt(r['history_by_fin']):>20}")
        print("-" * len(header))
    print(f"submit və admit_next: N əməliyyatın ümumi vaxtı (ms).")
    print(f"history_by_fin: {HISTORY_QUERIES} sorğunun ümumi vaxtı (ms).")
    print(f"* = {PHASE_TIME_LIMIT:.0f} san. limit aşıldı, nəticə "
          f"ekstrapolyasiya ilə təxmin edilib.")


def save_chart(results, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib tapılmadı: 'pip install matplotlib' edin. "
              "Qrafik yaradılmadı.")
        return
    operations = [("submit", "submit (N əməliyyat)"),
                  ("admit_next", "admit_next (N əməliyyat)"),
                  ("history_by_fin",
                   f"history_by_fin ({HISTORY_QUERIES} sorğu)")]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))
    for ax, (key, title) in zip(axes, operations):
        for name in SYSTEMS:
            values = [max(results[name][n][key].ms, 1e-3) for n in SIZES]
            ax.plot(SIZES, values, marker="o", label=name)
            for n, value in zip(SIZES, values):
                if results[name][n][key].truncated:
                    ax.plot(n, value, marker="x", color="red",
                            markersize=11)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_title(title)
        ax.set_xlabel("N")
        ax.set_ylabel("Vaxt (ms)")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    fig.suptitle("Təcili Yardım Sistemi: Heap+Hash vs Sıralı Massiv "
                 "(qırmızı x = təxmini)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    print(f"Qrafik saxlanıldı: {path}")


def main():
    rng = random.Random(SEED)
    results = {name: {} for name in SYSTEMS}
    for n in SIZES:
        data = make_data(n, rng)
        queries = [data[rng.randrange(n)][0]
                   for _ in range(HISTORY_QUERIES)]
        for name, system_class in SYSTEMS.items():
            print(f"Ölçülür: N={n:,}, sistem={name} ...", flush=True)
            results[name][n] = benchmark_system(system_class, data, queries)
    print_table(results)
    save_chart(results, Path(__file__).with_name("benchmark_chart.png"))


if __name__ == "__main__":
    main()