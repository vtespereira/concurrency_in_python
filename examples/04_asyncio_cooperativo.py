"""
Exemplo 04 — Asyncio: Multitarefa Cooperativa
==============================================
Conceitos ilustrados:
  - Multitarefa cooperativa vs. preemptiva (Seção 4)
  - Corrotinas, await, async def (Seção 7)
  - Event loop e como o controle é cedido explicitamente
  - I/O Bound com asyncio

Demonstra como o asyncio usa um único thread para gerenciar
múltiplas tarefas concorrentes. O programador decide quando
ceder o controle com `await`.

Inspirado no cap. 21 do Python Fluente, 2ª Ed. (Luciano Ramalho).
"""

import asyncio
import time

import httpx

URLS = [
    "https://www.python.org",
    "https://www.github.com",
    "https://www.google.com",
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/1",
]


# ── Parte 1: Entendendo o await ──────────────────────────────────────

async def simple_task(name: str, seconds: float) -> str:
    """
    Corrotina simples que demonstra o mecanismo do await.
    Quando executamos `await asyncio.sleep(...)`, esta corrotina é
    suspensa e o controle volta para o event loop, que pode rodar
    outra corrotina enquanto esperamos.
    """
    print(f"  ▶ {name}: iniciou")
    await asyncio.sleep(seconds)  # Cede o controle aqui!
    print(f"  ✔ {name}: terminou após {seconds}s")
    return name


async def demo_await():
    """Mostra como o await permite que tarefas progridam juntas."""
    print("\n📌 PARTE 1: Entendendo o await")
    print("-" * 50)

    start = time.perf_counter()

    # asyncio.gather executa todas as corrotinas concorrentemente
    results = await asyncio.gather(
        simple_task("Tarefa-A", 2.0),
        simple_task("Tarefa-B", 1.0),
        simple_task("Tarefa-C", 1.5),
    )

    elapsed = time.perf_counter() - start

    print(f"\n  Resultados: {results}")
    print(f"  ⏱  Tempo total: {elapsed:.2f}s (não 4.5s!)")
    print(
        "\n  💡 As 3 tarefas (2s + 1s + 1.5s = 4.5s total)"
        "\n     rodaram em ~2s porque o await cede o controle"
        "\n     para o event loop enquanto cada uma espera."
    )


# ── Parte 2: Download concorrente com httpx ──────────────────────────

async def async_download(client: httpx.AsyncClient, url: str) -> tuple[str, int]:
    """Corrotina que faz um download HTTP sem bloquear o event loop."""
    resp = await client.get(url, follow_redirects=True, timeout=10)
    return url, resp.status_code


async def demo_downloads():
    """Compara download sequencial vs. concorrente com asyncio."""
    print("\n\n📌 PARTE 2: Downloads concorrentes com asyncio")
    print("-" * 50)

    # ── Sequencial (para comparação) ──
    print("\n  ⏳ Sequencial:")
    start = time.perf_counter()
    async with httpx.AsyncClient() as client:
        for url in URLS:
            _, status = await async_download(client, url)
            print(f"    ✔ {status} — {url}")
    t_seq = time.perf_counter() - start
    print(f"    ⏱  Tempo: {t_seq:.2f}s")

    # ── Concorrente com gather ──
    print("\n  🚀 Concorrente (asyncio.gather):")
    start = time.perf_counter()
    async with httpx.AsyncClient() as client:
        # Cria corrotinas pendentes e executa todas de uma vez
        tasks = [async_download(client, url) for url in URLS]
        results = await asyncio.gather(*tasks)
        for url, status in results:
            print(f"    ✔ {status} — {url}")
    t_conc = time.perf_counter() - start
    print(f"    ⏱  Tempo: {t_conc:.2f}s")

    print(f"\n  📊 Speedup: {t_seq / t_conc:.1f}x mais rápido!")


# ── Parte 3: Diferença entre criar e executar uma corrotina ──────────

async def demo_coroutine_vs_task():
    """Mostra a diferença entre um objeto corrotina e uma Task."""
    print("\n\n📌 PARTE 3: Corrotina vs. Task")
    print("-" * 50)

    # Chamar uma função async retorna um OBJETO corrotina (não executa!)
    coro = simple_task("Exemplo", 0.1)
    print(f"  Tipo do objeto: {type(coro)}")
    print(f"  Repr: {coro!r}")
    print("  ⚠  A corrotina ainda NÃO executou!")

    # Para executar, precisamos agendar no event loop via await ou create_task
    print("\n  Agendando com await...")
    result = await coro
    print(f"  Resultado: {result}")

    # create_task agenda a corrotina para execução imediata no event loop
    print("\n  Agendando com create_task...")
    task = asyncio.create_task(simple_task("ViaTask", 0.1))
    print(f"  Tipo: {type(task)}")
    print(f"  Status: {'rodando' if not task.done() else 'finalizada'}")
    result = await task
    print(f"  Resultado: {result}")


async def main():
    print("=" * 60)
    print("  ASYNCIO: Multitarefa Cooperativa")
    print("=" * 60)

    await demo_await()
    await demo_downloads()
    await demo_coroutine_vs_task()

    print(
        "\n\n💡 RESUMO — Multitarefa Cooperativa (asyncio):"
        "\n   • Um único thread gerencia milhares de tarefas"
        "\n   • O programador escolhe onde ceder controle (await)"
        "\n   • Não há race conditions sem dados compartilhados"
        "\n   • Ideal para I/O Bound com muitas conexões simultâneas"
    )


if __name__ == "__main__":
    asyncio.run(main())
