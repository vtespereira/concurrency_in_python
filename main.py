import subprocess
import sys
from pathlib import Path

EXAMPLES_DIR = Path(__file__).parent / "examples"

EXAMPLES = [
    ("01_sequencial_vs_concorrente.py", "Sequencial vs. Concorrente (I/O Bound)"),
    ("02_gil_em_acao.py", "A GIL em Ação: Threads vs. Processos (CPU Bound)"),
    ("03_race_condition.py", "Race Condition (Condição de Corrida)"),
    ("04_asyncio_cooperativo.py", "Asyncio: Multitarefa Cooperativa"),
    ("05_caso_real_web_scraper.py", "Caso Real: Web Scraper com Progresso"),
    ("06_comparativo_final.py", "Comparativo Final: Quando Usar Cada Abordagem"),
]


def show_menu():
    print("=" * 60)
    print("  Concorrência e Assincronismo em Python")
    print("  Escolha um exemplo para executar:")
    print("=" * 60)

    for i, (_, title) in enumerate(EXAMPLES, 1):
        print(f"  [{i}] {title}")

    print(f"  [0] Sair")
    print()


def run_example(filename: str):
    path = EXAMPLES_DIR / filename
    print(f"\n{'─' * 60}")
    print(f"  ▶ Executando: {filename}")
    print(f"{'─' * 60}\n")
    subprocess.run([sys.executable, str(path)])


def main():
    while True:
        show_menu()

        choice = input("  ➜ Digite o número do exemplo: ").strip()

        if choice == "0":
            print("\n  Até mais! 👋\n")
            break

        if not choice.isdigit() or not (1 <= int(choice) <= len(EXAMPLES)):
            print("\n  ⚠ Opção inválida. Tente novamente.\n")
            continue

        filename, _ = EXAMPLES[int(choice) - 1]
        run_example(filename)

        print()
        input("  Pressione Enter para voltar ao menu...")
        print()


if __name__ == "__main__":
    main()
