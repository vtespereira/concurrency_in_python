# Concorrência e Assincronismo em Python

## 1. O que é Concorrência?

Concorrência é a habilidade de **estruturar** um programa para lidar com múltiplas tarefas ao mesmo tempo. As tarefas progridem juntas, mas não necessariamente no mesmo instante.

### Concorrência ≠ Paralelismo

|               | Concorrência                           | Paralelismo                        |
| ------------- | -------------------------------------- | ---------------------------------- |
| **Foco**      | Estrutura                              | Execução                           |
| **Definição** | Lidar com muitas coisas ao mesmo tempo | Fazer muitas coisas ao mesmo tempo |
| **Requisito** | Apenas software                        | Hardware (múltiplos núcleos)       |

> Todo sistema paralelo é concorrente, mas nem todo sistema concorrente é paralelo.

**Analogia:** Um cozinheiro sozinho que alterna entre cortar legumes e vigiar o forno é concorrente. Dois cozinheiros trabalhando ao mesmo tempo são paralelos.

---

## 2. Unidades de Execução: Processos vs. Threads

### Processos

Um processo é um **programa em execução** no sistema operacional.

- **Isolamento:** Cada processo tem seu próprio espaço de memória. Um processo não acessa recursos de outro.
- **Custo:** Criar um processo é pesado — envolve alocar recursos e carregar uma nova instância do interpretador Python.
- **Comunicação:** Exige serialização de objetos (IPC), o que adiciona overhead.

### Threads

Uma thread é um **contexto de execução dentro de um processo**.

- **Compartilhamento:** Múltiplas threads dentro do mesmo processo compartilham memória e recursos.
- **Leveza:** Criar uma thread é muito mais barato que criar um processo.
- **Risco:** Compartilhar memória = risco de **race conditions** (condições de corrida).

> 📎 **Exemplo prático:** [`03_race_condition.py`](examples/03_race_condition.py) — demonstra o perigo de threads acessando dados compartilhados sem sincronização e como resolver com `Lock`.

---

## 3. Troca de Contexto (Context Switching)

Como um computador com poucos núcleos roda milhares de threads e processos "ao mesmo tempo"?

O sistema operacional usa **multitarefa preemptiva**: um agendador decide quando pausar uma unidade de execução para dar lugar a outra. Esse mecanismo é a **troca de contexto** — salvar o estado atual (registradores, ponteiros) e restaurar o da próxima tarefa.

**O custo:** se houver threads demais disputando CPU, o sistema pode gastar mais tempo trocando contextos do que executando código real.

---

## 4. Tipos de Multitarefa

Existem duas formas de gerenciar a alternância entre tarefas:

### Multitarefa Preemptiva (Threads / Processos)

- O **sistema operacional** decide quando pausar e retomar cada tarefa.
- O desenvolvedor **não tem controle** sobre quando a troca acontece.
- A ordem de execução é **não-determinística** — pode variar a cada execução.

### Multitarefa Cooperativa (Asyncio)

- O **programador** decide onde ceder o controle, usando `await`.
- A tarefa só pausa quando ela mesma indica que pode esperar.
- A ordem de execução é **determinística** e previsível.

> 📎 **Exemplo prático:** [`04_asyncio_cooperativo.py`](examples/04_asyncio_cooperativo.py) — demonstra o `await` cedendo controle ao event loop e a diferença entre corrotina e Task.

---

## 5. I/O Bound vs. CPU Bound

Para escolher a ferramenta certa, identifique o **gargalo** do seu programa:

### I/O Bound (Limitado por Entrada/Saída)

A tarefa gasta a maior parte do tempo **esperando** algo externo: rede, disco, banco de dados.

- A CPU fica ociosa enquanto espera.
- **Solução:** Threads ou Asyncio — intercalar esperas é eficiente.

### CPU Bound (Limitado por Processamento)

A tarefa exige **computação intensa**: cálculos matemáticos, criptografia, processamento de dados.

- O gargalo é o próprio hardware da CPU.
- **Solução:** Multiprocessing — usar múltiplos núcleos com processos independentes.

> 📎 **Exemplo prático:** [`01_sequencial_vs_concorrente.py`](examples/01_sequencial_vs_concorrente.py) — compara downloads HTTP sequenciais vs. concorrentes com `ThreadPoolExecutor`, mostrando o ganho em tarefas I/O Bound.

---

## 6. A GIL (Global Interpreter Lock)

A GIL é um lock global do CPython que garante que **apenas uma thread execute bytecode Python por vez**, independentemente do número de núcleos.

### Por que existe?

Para proteger o gerenciamento interno de memória do Python (contagem de referências) e simplificar extensões em C.

### Impacto prático

| Cenário       | Impacto da GIL                                                                  |
| ------------- | ------------------------------------------------------------------------------- |
| **I/O Bound** | Quase nulo — o Python libera a GIL durante chamadas de sistema (rede, disco)    |
| **CPU Bound** | Severo — threads disputando CPU podem ser **mais lentas** que código sequencial |

### Como contornar?

Usando **processos** (`ProcessPoolExecutor`). Cada processo Python tem seu próprio interpretador e sua própria GIL independente.

> 📎 **Exemplo prático:** [`02_gil_em_acao.py`](examples/02_gil_em_acao.py) — compara sequencial vs. threads vs. processos para verificação de primalidade, demonstrando que threads não aceleram CPU Bound.

---

## 7. As Ferramentas do Python

### `concurrent.futures` — Interface de alto nível

A biblioteca `concurrent.futures` oferece uma API **unificada** para threads e processos:

- **`ThreadPoolExecutor`** — pool de threads para tarefas I/O Bound.
- **`ProcessPoolExecutor`** — pool de processos para tarefas CPU Bound.
- **`executor.map()`** — distribui uma função por um iterável, preservando a ordem.
- **`executor.submit()` + `as_completed()`** — submete tarefas individuais e processa resultados conforme chegam.

> 📎 **Exemplo prático:** [`05_caso_real_web_scraper.py`](examples/05_caso_real_web_scraper.py) — web scraper real usando `submit` + `as_completed` com barra de progresso e tratamento de erros.

### `asyncio` — Multitarefa cooperativa

O `asyncio` é a solução nativa do Python para concorrência cooperativa em uma única thread:

- **`async def`** — define uma corrotina.
- **`await`** — suspende a corrotina e devolve o controle ao event loop.
- **`asyncio.gather()`** — executa múltiplas corrotinas concorrentemente.
- **`asyncio.run()`** — inicia o event loop e executa a corrotina principal.

> 📎 **Exemplo prático:** [`04_asyncio_cooperativo.py`](examples/04_asyncio_cooperativo.py) — demonstra `await`, `gather`, e a diferença entre objeto corrotina e `Task`.

---

## 8. Guia de Decisão: Qual abordagem usar?

```
┌─────────────────────┬────────────────────┬──────────────────────────────────┐
│ Tipo de Tarefa      │ Ferramenta         │ Por quê?                         │
├─────────────────────┼────────────────────┼──────────────────────────────────┤
│ I/O Bound           │ Threads ou Asyncio │ CPU ociosa — intercalar esperas  │
│ (poucas tarefas)    │                    │ é eficiente e leve               │
├─────────────────────┼────────────────────┼──────────────────────────────────┤
│ I/O Bound           │ Asyncio            │ Uma thread gerencia milhares     │
│ (muitas tarefas)    │                    │ de conexões sem overhead do SO   │
├─────────────────────┼────────────────────┼──────────────────────────────────┤
│ CPU Bound           │ Processos          │ Cada processo tem sua própria    │
│                     │                    │ GIL — usa múltiplos núcleos      │
├─────────────────────┼────────────────────┼──────────────────────────────────┤
│ CPU + I/O (misto)   │ Processos +        │ Processos para cálculo pesado,   │
│                     │ Asyncio/Threads    │ async/threads para esperas       │
└─────────────────────┴────────────────────┴──────────────────────────────────┘
```

> 📎 **Exemplo prático:** [`06_comparativo_final.py`](examples/06_comparativo_final.py) — benchmark completo comparando todas as abordagens em cenários I/O Bound e CPU Bound, com visualização dos resultados.

---

## Referências

- Ramalho, Luciano. _Python Fluente_, 2ª Edição — Capítulos 19, 20 e 21. Disponível em: https://pythonfluente.com/2/
