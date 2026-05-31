Este material foi elaborado para servir como uma base teórica e prática sólida para a sua apresentação sobre **Concorrência e Assincronismo em Python**. Como especialista no tema, estruturei os conceitos de forma progressiva, partindo das unidades fundamentais até a aplicação prática com exemplos de código, sempre focando na clareza para quem lida com Python diariamente.

---

# Concorrência e Assincronismo em Python: Guia de Base

## 1. O que é Concorrência?

A concorrência é a habilidade de um sistema de estruturar tarefas para que elas possam progredir juntas, visando atingir um objetivo. É importante não confundir **concorrência** com **paralelismo**:

- **Concorrência:** É sobre estruturar o código para lidar com muitas coisas ao mesmo tempo. Pode ocorrer em tempo sobreposto (uma tarefa inicia antes da outra terminar) ou em paralelo.
- **Paralelismo:** É sobre execução. É a habilidade de realizar múltiplas operações computacionais ao mesmo tempo, o que exige hardware com múltiplos núcleos de CPU ou múltiplas CPUs.

Em resumo: todo sistema paralelo é concorrente, mas nem todo sistema concorrente é paralelo.

## 2. Unidades de Execução: Processos vs. Threads

### O que são Processos?

Um processo representa um programa em execução no sistema operacional.

- **Isolamento:** Cada processo possui seu próprio espaço de memória, variáveis globais e descritores de arquivos. Por serem isolados, um processo não acessa recursos de outro, o que aumenta a segurança e estabilidade (um processo travado não derruba o sistema inteiro).
- **Custo:** Criar um processo é uma operação "pesada" para o sistema, pois envolve a alocação de recursos específicos e o carregamento de uma nova instância do interpretador Python.
- **Comunicação:** A comunicação entre processos (IPC) é complexa e exige a serialização de objetos (converter dados em bytes), o que gera um custo adicional de processamento.

### O que são Threads?

Uma thread (ou "fio da meada") é o contexto de execução dentro de um processo.

- **Compartilhamento:** Múltiplas threads podem existir dentro de um único processo e compartilham todos os seus recursos e espaço de memória.
- **Leveza:** Threads são muito mais leves que processos, pois não precisam criar novos recursos, apenas utilizar o que já foi alocado para o processo pai.
- **Riscos:** Como compartilham memória, se duas threads tentarem atualizar o mesmo objeto simultaneamente, podem ocorrer **condições de corrida** (race conditions) e corrupção de dados.

## 3. O Sistema Operacional e a Troca de Contexto

Como um computador com, por exemplo, 16 núcleos consegue lidar com milhares de processos e threads rodando "ao mesmo tempo"?.

- **Multitarefa Preemptiva:** O sistema operacional utiliza um agendador que decide quando pausar uma unidade de execução para dar lugar a outra.
- **Troca de Contexto (Context Switching):** Quando o SO troca de uma thread/processo para outro, ele precisa salvar o estado atual (registradores, ponteiros) e restaurar o contexto da próxima tarefa.
- **Overhead:** Esse processo de salvar e restaurar contextos tem um custo. Se houver threads demais disputando CPU, o sistema pode gastar mais tempo trocando contextos do que executando o código real.

## 4. Tipos de Concorrência e Multitarefa

Existem duas formas principais de gerenciar a alternância entre tarefas:

1.  **Multitarefa Preemptiva (Threads e Processos):** O desenvolvedor não tem controle sobre quando a troca ocorre; o sistema operacional decide com base em seus próprios critérios.
2.  **Multitarefa Cooperativa (Asyncio):** O controle da execução é cedido explicitamente pelo desenvolvedor através de palavras-chave (como `await`). A tarefa só pausa quando ela mesma decide que pode esperar, devolvendo o controle ao "loop de eventos".

## 5. Operações I/O Bound vs. CPU Bound

Para decidir qual técnica usar, você precisa identificar o gargalo (fator limitante) do seu programa:

### I/O Bound (Limitado por Entrada/Saída)

- **O que é:** A tarefa gasta a maior parte do tempo esperando por algo externo: disco rígido, requisições de rede ou funções como `sleep`.
- **Comportamento:** A CPU fica ociosa enquanto os dados não chegam.
- **Solução em Python:** **Threads** ou **Asyncio**. Como a CPU não está trabalhando pesado, podemos intercalar muitas esperas de forma eficiente.

### CPU Bound (Limitado por Processamento)

- **O que é:** A tarefa exige computação intensa e faz o núcleo da CPU bater em 100% de uso: cálculos matemáticos complexos, renderização de vídeo, criptografia ou machine learning.
- **Comportamento:** O gargalo é o próprio hardware da CPU.
- **Solução em Python:** **Multiprocessing**. Como a GIL impede que múltiplas threads usem Python simultaneamente para processamento, você precisa de múltiplos processos para usar múltiplos núcleos.

## 6. O que é a GIL (Global Interpreter Lock)?

O GIL é um lock global do interpretador CPython que garante que **apenas uma thread execute bytecode Python por vez**, independentemente de quantos núcleos a CPU possua.

- **Por que existe?** Para proteger o gerenciamento interno de memória do Python (contagem de referências) contra race conditions e simplificar a implementação de extensões em C.
- **Impacto no I/O Bound:** Quase nulo. O Python libera o GIL durante chamadas de sistema, como leitura de arquivos ou espera por rede.
- **Impacto no CPU Bound:** Severo. Threads Python disputando CPU podem ser mais lentas que um código sequencial simples devido ao custo da disputa pelo lock.
- **Como contornar?** Usando **processos**, pois cada processo Python tem seu próprio interpretador e seu próprio GIL independente.
