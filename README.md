# Motor determinístico e AC-3 para o Tapa

> **Autor do motor: Juan Ramón Belchior de França Silva** (CT-208, Matemática Computacional, ITA, 2026). Este repositório publica o código como ele foi distribuído, sem alterações, para que trabalhos que usam o motor (como o [Tapa-Dataset](https://github.com/filipeandersonn/Tapa-Dataset)) possam referenciá-lo. Os módulos dizem que podem ser copiados para qualquer projeto; cite o autor ao usar.


Dois módulos em Python puro (só a biblioteca padrão, Python 3.8+) para usar no seu solucionador de Tapa:

| Arquivo | O que faz |
|---|---|
| `tapa_ac3.py` | **AC-3 nas pistas**: padrões de cada pista, leitura e escrita de tabuleiros e a função `ac3()` |
| `tapa_motor.py` | **Motor determinístico completo**: AC-3 + regra do 2x2 + conectividade (Tarjan), até o ponto fixo; funções `aplicar_motor()` e `MotorDeterministico` (para usar dentro de uma busca) |
| `exemplo.py` | exemplos prontos para rodar |

Todas as deduções são **absolutas**: cada casa que o motor decide tem aquela cor em **toda** solução do tabuleiro dado. Não há heurística nem chute aqui. A escolha de onde chutar fica por sua conta.

Autor: Juan Ramón Belchior de França Silva (CT-208, Matemática Computacional, 2026).

## Instalação

Copie `tapa_ac3.py` e `tapa_motor.py` para a pasta do seu projeto (os dois precisam ficar juntos: o motor usa o AC-3). Para ver funcionando:

```bash
python3 exemplo.py
python3 exemplo.py caminho/para/boards.json   # roda o motor em todos os tabuleiros do frontend
```

## Início rápido

### Rodar o AC-3 num tabuleiro

```python
from tapa_ac3 import ac3, ler_texto

grade = ler_texto("""
    2  .  .  .  .  .  .
    .  .  .  .  .  .  .
    .  .  1  .  .  5  .
    2  .  .  3  .  .  .
    .  . 1,1 .  .  .  .
    .  . 1,1,3 . 2,3 . .
    .  .  .  .  .  .  .
""")
r = ac3(grade)
print(r)          # grade + "(27 deduções; 14 casas sem cor)"
```

### Rodar o motor completo

```python
from tapa_motor import aplicar_motor

r = aplicar_motor(grade)                     # AC-3 + 2x2 + conectividade
print(r)                                     # "(41 deduções; resolvido)"
r = aplicar_motor(grade, regras=("ac3", "2x2"))   # escolha quais regras usar
```

### O que vem no resultado (`Resultado`)

| Campo | Significado |
|---|---|
| `r.ok` | `False` = contradição: o tabuleiro, como está, não tem solução |
| `r.resolvido` | `True` = nenhuma casa ficou sem cor (e sem contradição) |
| `r.grade` | o tabuleiro depois das deduções, no mesmo formato da entrada |
| `r.deducoes` | lista `(linha, coluna, cor, regra)` na ordem em que aconteceram; `regra` é `'AC-3'`, `'2x2'` ou `'conectividade'` |
| `r.desconhecidas` | quantas casas livres continuam sem cor |
| `r.dominios` | `{(linha, coluna) da pista: padrões que ainda servem}` |

## Formato do tabuleiro

Uma **grade** é uma lista de linhas. Cada casa é:

| Valor | Significado |
|---|---|
| `None` (ou `-1`, `'.'`) | desconhecida |
| `0` (ou `'x'`) | branca |
| `1` (ou `'#'`) | preta |
| tupla, ex. `(3,)`, `(1, 3)`, `('?',)`, `(3, '?')` | pista (`'?'` = bloco de tamanho qualquer); também aceita texto: `'1 3'`, `'1,3'`, `'?'`, `'-'` |

Linhas e colunas começam em 0, de cima para baixo e da esquerda para a direita.

Funções de leitura e escrita (em `tapa_ac3`):

- `ler_texto(texto)`: uma linha do tabuleiro por linha de texto, casas separadas por espaços: `.` desconhecida, `#` preta, `x` branca, `3` / `1,3` / `?` / `3,?` pistas.
- `para_texto(grade)`: o caminho inverso (bom para imprimir).
- `ler_json_frontend(tabuleiro)`: um item do `boards.json` / `boards-gridpuzzle.json` do Tapa-Puzzle-Frontend (`{"width", "height", "cells": [{"type": "clue", "label": "1 3"}, ...]}`; o `"-"` do dataset vira `?`).

## Usando o motor dentro da sua busca

`MotorDeterministico` guarda o estado e propaga de forma **incremental**: depois de um chute, só as restrições que envolvem a casa chutada voltam para a fila (é o MAC, *Maintaining Arc Consistency*). Para desfazer um chute, use `salvar()` e `restaurar()`.

```python
from tapa_motor import MotorDeterministico, PRETA, BRANCA

def resolver(motor):
    if motor.resolvido():
        return True
    r, c = min(motor.desconhecidas)        # <- coloque aqui a SUA heurística
    for cor in (PRETA, BRANCA):
        foto = motor.salvar()
        if motor.decidir(r, c, cor) and resolver(motor):   # decidir() já propaga
            return True
        motor.restaurar(foto)              # desfaz o chute e tudo o que ele deduziu
    return False

motor = MotorDeterministico(grade)
if motor.propagar() and resolver(motor):   # propagar(): regras no tabuleiro todo (raiz)
    print(motor.grade())
```

| Método / atributo | O que faz |
|---|---|
| `MotorDeterministico(grade, regras=("ac3", "2x2", "conectividade"))` | cria o motor (a grade de entrada não é modificada) |
| `propagar(casas_alteradas=None)` | aplica as regras até o ponto fixo; `False` = contradição. Sem argumento, revisa tudo; com uma lista de casas, só o que elas afetam |
| `decidir(r, c, cor)` | põe a cor e propaga a partir dessa casa; `False` = contradição |
| `salvar()` / `restaurar(foto)` | foto do estado / volta para ela (a mesma foto pode ser reutilizada) |
| `desconhecidas` | conjunto das casas `(r, c)` ainda sem cor |
| `resolvido()` | `True` se não sobrou casa sem cor; com a última propagação `True`, é uma **solução válida** |
| `cor(r, c)`, `grade()`, `deducoes`, `resultado()` | consulta do estado |

Se `decidir()` ou `propagar()` devolver `False`, o estado fica pela metade: chame `restaurar()`.

## O que cada regra deduz

1. **AC-3 nas pistas** (`tapa_ac3`). Cada pista tem um domínio de **padrões**, as colorações dos seus 8 vizinhos (lidos em sentido horário a partir do canto superior esquerdo) que satisfazem os números. O anel tem só 256 colorações, então os padrões válidos são calculados uma vez e guardados em cache. Revisar uma pista apaga os padrões que contradizem casas já decididas; se todos os padrões que sobram concordam numa casa, ela está decidida; se nenhum sobra, é contradição.
2. **2x2**: três pretas num quadrado 2x2 ⇒ a quarta é branca; quatro pretas ⇒ contradição.
3. **Conectividade** (algoritmo de Tarjan, pontos de articulação). No grafo das casas pretas e desconhecidas (vizinhança ortogonal):
   - desconhecida que não alcança as pretas ⇒ **branca**;
   - desconhecida que é ponto de articulação separando pretas ⇒ **preta**;
   - pretas em pedaços diferentes ⇒ contradição.

   Uma única busca em profundidade faz tudo isso em O(N) (a função `deducoes_conectividade` pode ser usada sozinha).

As regras das pistas e do 2x2 ficam numa fila, como no AC-3: cada casa decidida devolve à fila só as restrições que a envolvem. A conectividade olha o tabuleiro todo, então só roda quando a fila esvazia e algo mudou.

| Pista | 1 | 3 | 1 1 | 1 2 | 2 2 | 1 1 1 1 | ? | 3 ? |
|---|---|---|---|---|---|---|---|---|
| Padrões válidos (`padroes_validos`) | 8 | 8 | 20 | 32 | 12 | 2 | 57 | 44 |

## Como foi testado

Em 833 tabuleiros reais (653 do Pencil Puzzle Bench e 180 do GridPuzzle):

- deduz **exatamente as mesmas casas** que o solucionador do trabalho original, nos 833;
- **nenhuma dedução** (do AC-3 ou do motor) contradiz os 180 gabaritos do GridPuzzle;
- a propagação incremental (`decidir`) chega ao mesmo resultado que propagar o tabuleiro todo de novo;
- o backtracking do `exemplo.py`, usando o motor, resolve tabuleiros que exigem chute, e as soluções passam num verificador independente.

## Desempenho e limites

- Motor na raiz de um tabuleiro: mediana de **0,5 ms**; o mais lento dos 833 leva cerca de 14 ms (o 44x44, cerca de 8 ms).
- Sozinho, o motor resolve **140 dos 833** tabuleiros. Nos outros, é preciso busca, e é aí que entra a sua heurística. Uma busca ingênua como a do exemplo resolve os pequenos, mas fica lenta nos grandes: a escolha da casa faz muita diferença.
- O estado salvo por `salvar()` é uma cópia do tabuleiro (O(N) por foto): simples e seguro, mas não o mais rápido para buscas muito profundas.
