"""
Exemplo 02 — A GIL em Ação: Threads vs. Processos (CPU Bound)
=============================================================
Conceitos ilustrados:
  - GIL — Global Interpreter Lock (Seção 6 do roteiro)
  - CPU Bound vs I/O Bound (Seção 5)
  - ProcessPoolExecutor vs ThreadPoolExecutor (Seção 7)
  - Processos vs Threads (Seção 2)

Demonstra que para tarefas CPU Bound:
  - Threads NÃO melhoram a performance (por causa da GIL)
  - Processos SIM, pois cada um tem seu próprio interpretador e GIL

Inspirado no exemplo de verificação de primalidade do cap. 19
do Python Fluente, 2ª Ed. (Luciano Ramalho).
"""

import math
import os
import time
from concurrent import futures

NUMBERS = [
    9_999_999_999_999_917,
    9_999_999_999_999_931,
    9_999_999_999_999_937,
    9_999_999_999_999_943,
    7_777_777_777_777_753,
    7_777_777_777_777_723,
    # Números menores para manter rápido em CPUs mais fracas
    5_000_111_000_222_021,
    5_000_111_000_222_043,
]


def is_prime(n: int) -> tuple[int, bool]:
    """
    Verifica se n é primo — operação 100% CPU Bound.
    Nenhuma operação de I/O acontece aqui.
    """
    if n < 2:
        return n, False
    if n == 2:
        return n, True
    if n % 2 == 0:
        return n, False
    root = int(math.isqrt(n))
    for i in range(3, root + 1, 2):
        if n % i == 0:
            return n, False
    return n, True


def sequential() -> float:
    print("\n⏳ Modo SEQUENCIAL")
    print("-" * 55)

    start = time.perf_counter()
    for n in NUMBERS:
        _, prime = is_prime(n)
        label = "✔ primo" if prime else "✘ composto"
        print(f"  {label}: {n:_}")
    elapsed = time.perf_counter() - start
    print(f"\n  ⏱  Tempo: {elapsed:.2f}s")
    return elapsed


def with_threads(max_workers: int | None = None) -> float:
    workers = max_workers or os.cpu_count()
    print(f"\n🧵 Modo THREADS ({workers} workers)")
    print("-" * 55)

    start = time.perf_counter()
    with futures.ThreadPoolExecutor(max_workers=workers) as executor:
        for n, prime in executor.map(is_prime, NUMBERS):
            label = "✔ primo" if prime else "✘ composto"
            print(f"  {label}: {n:_}")
    elapsed = time.perf_counter() - start
    print(f"\n  ⏱  Tempo: {elapsed:.2f}s")
    return elapsed


def with_processes(max_workers: int | None = None) -> float:
    workers = max_workers or os.cpu_count()
    print(f"\n⚙️  Modo PROCESSOS ({workers} workers)")
    print("-" * 55)

    start = time.perf_counter()
    with futures.ProcessPoolExecutor(max_workers=workers) as executor:
        for n, prime in executor.map(is_prime, NUMBERS):
            label = "✔ primo" if prime else "✘ composto"
            print(f"  {label}: {n:_}")
    elapsed = time.perf_counter() - start
    print(f"\n  ⏱  Tempo: {elapsed:.2f}s")
    return elapsed


def main():
    print("=" * 60)
    print("  GIL EM AÇÃO: Threads vs. Processos (CPU Bound)")
    print(f"  CPUs disponíveis: {os.cpu_count()}")
    print("=" * 60)

    t_seq = sequential()
    t_threads = with_threads()
    t_proc = with_processes()

    print("\n" + "=" * 60)
    print("  📊 RESULTADOS")
    print("=" * 60)
    print(f"  Sequencial:   {t_seq:.2f}s (baseline)")
    print(f"  Threads:      {t_threads:.2f}s ({t_seq / t_threads:.1f}x)")
    print(f"  Processos:    {t_proc:.2f}s ({t_seq / t_proc:.1f}x)")

    print(
        "\n💡 Observe que threads NÃO aceleram tarefas CPU Bound!"
        "\n   A GIL permite apenas uma thread executar bytecode por vez."
        "\n   Processos contornam isso: cada um tem seu próprio GIL."
    )


if __name__ == "__main__":
    main()
