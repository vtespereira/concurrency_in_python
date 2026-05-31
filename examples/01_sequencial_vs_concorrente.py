"""
Exemplo 01 — Sequencial vs. Concorrente (I/O Bound)
====================================================
Conceitos ilustrados:
  - O que é concorrência (Seção 1 do roteiro)
  - I/O Bound vs CPU Bound (Seção 5)
  - ThreadPoolExecutor (concurrent.futures)

Demonstra como tarefas I/O Bound se beneficiam enormemente de
concorrência: enquanto uma thread espera a resposta da rede,
outras threads podem trabalhar.

Inspirado no exemplo de download de bandeiras do cap. 20
do Python Fluente, 2ª Ed. (Luciano Ramalho).
"""

import time
from concurrent import futures

import httpx

URLS = [
    "https://www.python.org",
    "https://www.github.com",
    "https://www.google.com",
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/1",
]


def download(url: str) -> tuple[str, int]:
    """Faz uma requisição HTTP e retorna a URL e o status."""
    resp = httpx.get(url, follow_redirects=True, timeout=10)
    return url, resp.status_code


# ── Abordagem 1: Sequencial ─────────────────────────────────────────
def sequential() -> float:
    """Cada download só começa quando o anterior termina."""
    print("\n⏳ Modo SEQUENCIAL")
    print("-" * 50)

    start = time.perf_counter()

    for url in URLS:
        url, status = download(url)
        print(f"  ✔ {status} — {url}")

    elapsed = time.perf_counter() - start
    print(f"\n  ⏱  Tempo total: {elapsed:.2f}s")
    return elapsed


# ── Abordagem 2: Concorrente com Threads ─────────────────────────────
def concurrent_threads(max_workers: int = 5) -> float:
    """Múltiplas threads fazem downloads em paralelo."""
    print(f"\n🚀 Modo CONCORRENTE (ThreadPoolExecutor, {max_workers} workers)")
    print("-" * 50)

    start = time.perf_counter()

    with futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # executor.map preserva a ordem dos resultados
        results = executor.map(download, URLS)

        for url, status in results:
            print(f"  ✔ {status} — {url}")

    elapsed = time.perf_counter() - start
    print(f"\n  ⏱  Tempo total: {elapsed:.2f}s")
    return elapsed


def main():
    print("=" * 60)
    print("  SEQUENCIAL vs. CONCORRENTE (I/O Bound)")
    print("=" * 60)

    t_seq = sequential()
    t_conc = concurrent_threads()

    speedup = t_seq / t_conc
    print(f"\n📊 Speedup: {speedup:.1f}x mais rápido com threads!")
    print(
        "\n💡 Por quê? Em tarefas I/O Bound, a CPU fica ociosa esperando a rede."
        "\n   Threads permitem que outras tarefas aproveitem esse tempo ocioso."
    )


if __name__ == "__main__":
    main()
