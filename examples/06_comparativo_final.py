"""
Exemplo 06 — Comparativo Final: Quando Usar Cada Abordagem
===========================================================
Conceitos ilustrados:
  - Comparação direta: sequencial vs. threads vs. processos vs. asyncio
  - Escolha da ferramenta certa para cada tipo de problema
  - Resumo prático de todos os conceitos do roteiro

Este exemplo final compara todas as abordagens em dois cenários:
  1. I/O Bound (simulação de rede com sleep)
  2. CPU Bound (cálculo de checksum)

Inspirado nos caps. 19, 20 e 21 do Python Fluente, 2ª Ed. (Luciano Ramalho).
"""

import asyncio
import hashlib
import os
import time
from concurrent import futures


# ── Tarefas de teste ─────────────────────────────────────────────────

def io_bound_task(task_id: int) -> int:
    """Simula operação de rede — a CPU fica ociosa."""
    time.sleep(0.5)
    return task_id


async def async_io_bound_task(task_id: int) -> int:
    """Versão assíncrona da tarefa I/O Bound."""
    await asyncio.sleep(0.5)
    return task_id


def cpu_bound_task(task_id: int) -> int:
    """Cálculo pesado de CPU — calcula hashes repetidamente."""
    data = f"task-{task_id}".encode()
    for _ in range(500_000):
        data = hashlib.sha256(data).digest()
    return task_id


NUM_TASKS = 10


# ── Benchmarks I/O Bound ─────────────────────────────────────────────

def benchmark_io_sequential() -> float:
    start = time.perf_counter()
    for i in range(NUM_TASKS):
        io_bound_task(i)
    return time.perf_counter() - start


def benchmark_io_threads() -> float:
    start = time.perf_counter()
    with futures.ThreadPoolExecutor(max_workers=NUM_TASKS) as executor:
        list(executor.map(io_bound_task, range(NUM_TASKS)))
    return time.perf_counter() - start


def benchmark_io_processes() -> float:
    start = time.perf_counter()
    with futures.ProcessPoolExecutor(max_workers=NUM_TASKS) as executor:
        list(executor.map(io_bound_task, range(NUM_TASKS)))
    return time.perf_counter() - start


async def _benchmark_io_asyncio() -> float:
    start = time.perf_counter()
    await asyncio.gather(*(async_io_bound_task(i) for i in range(NUM_TASKS)))
    return time.perf_counter() - start


def benchmark_io_asyncio() -> float:
    return asyncio.run(_benchmark_io_asyncio())


# ── Benchmarks CPU Bound ──────────────────────────────────────────────

NUM_CPU_TASKS = os.cpu_count() or 4


def benchmark_cpu_sequential() -> float:
    start = time.perf_counter()
    for i in range(NUM_CPU_TASKS):
        cpu_bound_task(i)
    return time.perf_counter() - start


def benchmark_cpu_threads() -> float:
    start = time.perf_counter()
    with futures.ThreadPoolExecutor(max_workers=NUM_CPU_TASKS) as executor:
        list(executor.map(cpu_bound_task, range(NUM_CPU_TASKS)))
    return time.perf_counter() - start


def benchmark_cpu_processes() -> float:
    start = time.perf_counter()
    with futures.ProcessPoolExecutor(max_workers=NUM_CPU_TASKS) as executor:
        list(executor.map(cpu_bound_task, range(NUM_CPU_TASKS)))
    return time.perf_counter() - start


# ── Exibição ──────────────────────────────────────────────────────────

def show_results(title: str, results: dict[str, float]):
    """Exibe os resultados com uma barra visual."""
    print(f"\n{'─' * 60}")
    print(f"  {title}")
    print(f"{'─' * 60}")

    max_time = max(results.values())

    for name, elapsed in results.items():
        bar_len = int((elapsed / max_time) * 30)
        bar = "█" * bar_len
        print(f"  {name:<16} {elapsed:>6.2f}s  {bar}")


def show_guide():
    """Exibe o guia de decisão final."""
    print(f"\n{'═' * 60}")
    print("  📋 GUIA DE DECISÃO: Qual abordagem usar?")
    print(f"{'═' * 60}")
    print("""
  ┌─────────────────┬───────────────┬───────────────────────┐
  │ Tipo de Tarefa  │ Ferramenta    │ Por quê?              │
  ├─────────────────┼───────────────┼───────────────────────┤
  │ I/O Bound       │ asyncio       │ Leve, escalável,      │
  │ (poucas tarefas)│  ou threads   │ sem overhead de proc. │
  ├─────────────────┼───────────────┼───────────────────────┤
  │ I/O Bound       │ asyncio       │ Milhares de tarefas   │
  │ (muitas tarefas)│               │ em um único thread    │
  ├─────────────────┼───────────────┼───────────────────────┤
  │ CPU Bound       │ processos     │ Cada processo tem     │
  │                 │               │ seu próprio GIL       │
  ├─────────────────┼───────────────┼───────────────────────┤
  │ CPU + I/O       │ processos +   │ Processos para CPU,   │
  │ (misto)         │ asyncio/thds  │ async/threads para IO │
  └─────────────────┴───────────────┴───────────────────────┘
    """)


def main():
    print("=" * 60)
    print("  COMPARATIVO FINAL: Sequencial vs. Threads")
    print("  vs. Processos vs. Asyncio")
    print(f"  CPUs: {os.cpu_count()} | Tarefas I/O: {NUM_TASKS}")
    print(f"  | Tarefas CPU: {NUM_CPU_TASKS}")
    print("=" * 60)

    # ── I/O Bound ──
    print("\n⏳ Executando benchmarks I/O Bound...")
    io_results = {
        "Sequencial": benchmark_io_sequential(),
        "Threads": benchmark_io_threads(),
        "Processos": benchmark_io_processes(),
        "Asyncio": benchmark_io_asyncio(),
    }
    show_results("📡 I/O BOUND (simulação de rede)", io_results)

    # ── CPU Bound ──
    print("\n⏳ Executando benchmarks CPU Bound (pode demorar)...")
    cpu_results = {
        "Sequencial": benchmark_cpu_sequential(),
        "Threads": benchmark_cpu_threads(),
        "Processos": benchmark_cpu_processes(),
    }
    show_results("🧮 CPU BOUND (cálculo intenso)", cpu_results)

    show_guide()


if __name__ == "__main__":
    main()
