# mediaq — Sequenciador de Mídia

Trabalho da disciplina Estrutura de Dados  
Universidade Federal do Ceará

## Como executar

1. Certifique-se de ter Python 3.10 ou superior instalado.
2. Na pasta raiz do projeto, execute:

```bash
python -m mediaq
```

## Exemplo de sessão

```bash
mediaq> library load library_exemplo.json
Biblioteca carregada: 12 faixas.

mediaq> playlist new rock
Playlist "rock" criada.

mediaq> playlist add 1
Faixa 1 adicionada.

mediaq> playlist add 5
Faixa 5 adicionada.

mediaq> playlist add 9
Faixa 9 adicionada.

mediaq> playlist show
1. Tempo Perdido - Legião Urbana (5:00)
2. Metamorfose Ambulante - Raul Seixas (3:50)
3. Pro Dia Nascer Feliz - Barão Vermelho (4:27)

mediaq> play
Tocando: "Tempo Perdido" — Legião Urbana (5:00)

mediaq> enqueue 12
Faixa 12 adicionada à fila Up Next.

mediaq> next
Tocando: "Balada do Louco" — Os Mutantes (4:00)

mediaq> next
Tocando: "Metamorfose Ambulante" — Raul Seixas (3:50)

mediaq> history
Metamorfose Ambulante — Raul Seixas [10:15:42]
Balada do Louco — Os Mutantes [10:15:38]
Tempo Perdido — Legião Urbana [10:15:30]

mediaq> smart-shuffle 4
Nova playlist gerada com 4 faixas (smart shuffle).

1. Tempo Perdido - Legião Urbana (5:00)
2. Malandragem - Cássia Eller (4:10)
3. Pro Dia Nascer Feliz - Barão Vermelho (4:27)
4. Balada do Louco - Os Mutantes (4:00)

mediaq> quit
Até mais!
```

## Fórmula do Smart Shuffle

A geração da playlist inteligente usa uma `PriorityQueue` onde cada faixa recebe uma chave numérica:

```text
chave = -(rating * 10) + penalidade_recente
```

- **Rating (peso maior):** o sinal negativo faz faixas com rating alto terem chave menor, saindo primeiro da fila.
- **penalidade_recente:** se a faixa estiver entre as 5 últimas tocadas no histórico, recebe `5 - posição_no_histórico` (entre 1 e 5). Caso contrário, recebe 0. Isso faz músicas tocadas recentemente saírem depois.

### Exemplo

| Faixa              | Rating | Penalidade              | Chave               |
| ------------------ | ------- | ----------------------- | ------------------- |
| Tempo Perdido      | 5.0     | 3 (tocada há pouco)     | -50 + 3 = **-47** |
| Malandragem        | 4.9     | 0                       | -49 + 0 = **-49** |
| Balada do Louco    | 4.9     | 0                       | -49 + 0 = **-49** |

Malandragem e Balada do Louco saem antes de Tempo Perdido, mesmo com rating igual, porque Tempo Perdido foi tocada recentemente.