"""
Exemplo 05 — Caso Real: Web Scraper com Barra de Progresso
==========================================================
Conceitos ilustrados:
  - futures.as_completed para processar resultados conforme chegam
  - Tratamento de erros em tarefas concorrentes
  - Padrão produtor/consumidor com futures
  - Aplicação prática de concorrência

Demonstra um caso de uso do mundo real: coletar dados de múltiplas
URLs concorrentemente, com tratamento de erros e progresso.

Inspirado no cap. 20 do Python Fluente, 2ª Ed. (Luciano Ramalho),
que mostra download progressivo com futures.as_completed.
"""

import time
from concurrent import futures
from dataclasses import dataclass

import httpx

# Sites variados para demonstrar cenários reais
SITES = {
    "Python": "https://www.python.org",
    "GitHub": "https://api.github.com",
    "JSONPlaceholder": "https://jsonplaceholder.typicode.com/posts/1",
    "HTTPBin-Headers": "https://httpbin.org/headers",
    "HTTPBin-IP": "https://httpbin.org/ip",
    "HTTPBin-Delay": "https://httpbin.org/delay/2",
    "Inexistente": "https://site-que-nao-existe-xyz-123.com",
    "Google": "https://www.google.com",
}


@dataclass
class SiteResult:
    name: str
    url: str
    status: int | None
    size: int
    elapsed: float
    error: str | None = None


def fetch_site(name: str, url: str) -> SiteResult:
    """Coleta informações de um site — executado em uma thread do pool."""
    start = time.perf_counter()
    try:
        resp = httpx.get(url, follow_redirects=True, timeout=5)
        return SiteResult(
            name=name,
            url=url,
            status=resp.status_code,
            size=len(resp.content),
            elapsed=time.perf_counter() - start,
        )
    except Exception as e:
        return SiteResult(
            name=name,
            url=url,
            status=None,
            size=0,
            elapsed=time.perf_counter() - start,
            error=type(e).__name__,
        )


def main():
    print("=" * 65)
    print("  WEB SCRAPER CONCORRENTE — futures.as_completed")
    print("=" * 65)

    total = len(SITES)
    completed = 0
    results: list[SiteResult] = []

    start = time.perf_counter()

    with futures.ThreadPoolExecutor(max_workers=5) as executor:
        # submit retorna um Future para cada tarefa
        future_to_name = {
            executor.submit(fetch_site, name, url): name
            for name, url in SITES.items()
        }

        # as_completed itera conforme cada Future termina (não na ordem de envio!)
        for future in futures.as_completed(future_to_name):
            completed += 1
            result = future.result()
            results.append(result)

            # Barra de progresso simples
            bar = "█" * completed + "░" * (total - completed)
            progress = f"[{bar}] {completed}/{total}"

            if result.error:
                print(f"  ✘ {progress} {result.name}: ERRO ({result.error})")
            else:
                kb = result.size / 1024
                print(
                    f"  ✔ {progress} {result.name}: "
                    f"{result.status} | {kb:.1f}KB | {result.elapsed:.2f}s"
                )

    elapsed = time.perf_counter() - start

    # Resumo
    successes = [r for r in results if r.error is None]
    failures = [r for r in results if r.error is not None]

    print(f"\n{'─' * 65}")
    print(f"  ⏱  Tempo total: {elapsed:.2f}s")
    print(f"  ✔ Sucessos: {len(successes)} | ✘ Falhas: {len(failures)}")

    if successes:
        total_kb = sum(r.size for r in successes) / 1024
        print(f"  📦 Total baixado: {total_kb:.1f}KB")

    print(
        "\n💡 futures.as_completed é ideal quando você quer:"
        "\n   • Processar resultados conforme chegam (não na ordem de envio)"
        "\n   • Mostrar progresso ao usuário"
        "\n   • Tratar erros individualmente sem perder os demais resultados"
    )


if __name__ == "__main__":
    main()
