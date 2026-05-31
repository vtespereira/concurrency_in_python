"""
Exemplo 03 — Race Condition (Condição de Corrida)
==================================================
Conceitos ilustrados:
  - Riscos do compartilhamento de memória entre threads (Seção 2)
  - Multitarefa preemptiva (Seção 4)
  - Por que threads exigem cuidado com dados compartilhados

Demonstra como múltiplas threads acessando o mesmo recurso sem
sincronização podem corromper dados — e como resolver com um Lock.

Referência: Cap. 19 do Python Fluente, 2ª Ed. (Luciano Ramalho).
"""

import threading
from concurrent import futures


class UnsafeCounter:
    """Contador que sofre race condition quando acessado por múltiplas threads."""

    def __init__(self):
        self.value = 0

    def increment(self):
        # Esta operação NÃO é atômica em Python!
        # Internamente: ler valor → somar 1 → gravar valor
        # O SO pode trocar de thread entre qualquer um desses passos.
        for _ in range(100_000):
            self.value += 1


class SafeCounter:
    """Contador protegido por Lock — seguro para múltiplas threads."""

    def __init__(self):
        self.value = 0
        self._lock = threading.Lock()

    def increment(self):
        for _ in range(100_000):
            with self._lock:
                # O Lock garante que apenas uma thread executa este bloco por vez
                self.value += 1


def test_counter(counter, label: str, num_threads: int = 10):
    expected = num_threads * 100_000

    print(f"\n{'─' * 50}")
    print(f"  {label}")
    print(f"  Threads: {num_threads} | Incrementos por thread: 100.000")
    print(f"  Valor esperado: {expected:_}")
    print(f"{'─' * 50}")

    with futures.ThreadPoolExecutor(max_workers=num_threads) as executor:
        # Todas as threads incrementam o MESMO contador
        tasks = [executor.submit(counter.increment) for _ in range(num_threads)]
        futures.wait(tasks)

    difference = expected - counter.value
    if difference == 0:
        print(f"  ✔ Valor final:   {counter.value:_}")
        print(f"  ✔ Resultado:     CORRETO! Nenhum incremento perdido.")
    else:
        print(f"  ✘ Valor final:   {counter.value:_}")
        print(f"  ✘ Perdidos:      {difference:_} incrementos!")
        print(f"  ✘ Resultado:     RACE CONDITION DETECTADA!")


def main():
    print("=" * 55)
    print("  RACE CONDITION: O Perigo de Dados Compartilhados")
    print("=" * 55)

    # Teste 1: Sem proteção
    test_counter(UnsafeCounter(), "🔓 Contador SEM Lock (inseguro)")

    # Teste 2: Com Lock
    test_counter(SafeCounter(), "🔒 Contador COM Lock (seguro)")

    print(
        "\n💡 Na multitarefa preemptiva, o SO pode interromper uma thread"
        "\n   a qualquer momento. Se duas threads modificam o mesmo dado"
        "\n   sem sincronização, o resultado é imprevisível."
        "\n"
        "\n   Soluções: Lock, Queue, ou evitar estado compartilhado."
    )


if __name__ == "__main__":
    main()
