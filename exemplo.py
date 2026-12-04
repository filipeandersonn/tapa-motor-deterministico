"""
exemplo.py — Como usar o tapa_ac3.py e o tapa_motor.py.

    python3 exemplo.py                         # exemplos 1 e 2
    python3 exemplo.py caminho/boards.json     # também o exemplo 3, com os tabuleiros do frontend
"""
import json
import sys
from collections import Counter

from tapa_ac3 import ac3, ler_json_frontend, ler_texto, para_texto
from tapa_motor import BRANCA, PRETA, MotorDeterministico, aplicar_motor

# ----------------------------------------------------------------------
# 1. AC-3 sozinho × motor completo
# ----------------------------------------------------------------------
# Tabuleiro grid-medium-7-2xm68, do GridPuzzle.
# Formato: '.' desconhecida, '#' preta, 'x' branca, números = pista ('1,3' = pista 1 3).
TABULEIRO_7X7 = ler_texto("""
    2  .  .  .  .  .  .
    .  .  .  .  .  .  .
    .  .  1  .  .  5  .
    2  .  .  3  .  .  .
    .  . 1,1 .  .  .  .
    .  . 1,1,3 . 2,3 . .
    .  .  .  .  .  .  .
""")


def exemplo_1():
    print("=" * 60)
    print("1. AC-3 sozinho × motor completo (grid-medium-7-2xm68)")
    print("=" * 60)
    so_ac3 = ac3(TABULEIRO_7X7)
    print("\nSó o AC-3 nas pistas:")
    print(so_ac3)
    motor = aplicar_motor(TABULEIRO_7X7)
    print("\nMotor completo (AC-3 + 2x2 + conectividade):")
    print(motor)
    por_regra = Counter(regra for _, _, _, regra in motor.deducoes)
    print("Deduções por regra:", dict(por_regra))


# ----------------------------------------------------------------------
# 2. O motor dentro de uma busca com retrocesso (backtracking)
# ----------------------------------------------------------------------
# Tabuleiro tapa-ericfox53-6x6 (Pencil Puzzle Bench): as regras sozinhas não
# decidem NENHUMA casa, então é preciso chutar.
TABULEIRO_6X6 = ler_texto("""
    .  .   .  .  .   .
    . 2,2  .  .  4   .
    .  .   .  .  .   .
    .  .   .  .  .   .
    . 2,2  .  . 2,3  .
    .  .   .  .  .   .
""")


def resolver(motor, estatisticas):
    """Busca em profundidade. A escolha da casa é a mais simples possível (a
    primeira casa desconhecida): troque pela SUA heurística."""
    estatisticas["nos"] += 1
    if motor.resolvido():
        return True
    r, c = min(motor.desconhecidas)
    for cor in (PRETA, BRANCA):
        foto = motor.salvar()
        if motor.decidir(r, c, cor) and resolver(motor, estatisticas):  # decidir() já propaga
            return True
        motor.restaurar(foto)  # desfaz o chute e tudo o que ele deduziu
    return False


def exemplo_2():
    print("\n" + "=" * 60)
    print("2. Backtracking simples usando o motor (tapa-ericfox53-6x6)")
    print("=" * 60)
    motor = MotorDeterministico(TABULEIRO_6X6)
    if not motor.propagar():  # raiz: aplica as regras no tabuleiro todo
        print("O tabuleiro não tem solução.")
        return
    print(f"Depois das regras na raiz: {len(motor.desconhecidas)} casas sem cor")
    estatisticas = {"nos": 0}
    if resolver(motor, estatisticas):
        print(f"Resolvido com {estatisticas['nos']} nós:")
        print(para_texto(motor.grade()))
    else:
        print("Sem solução.")


# ----------------------------------------------------------------------
# 3. Lendo os tabuleiros do frontend (boards.json)
# ----------------------------------------------------------------------
def exemplo_3(caminho):
    print("\n" + "=" * 60)
    print(f"3. Motor em todos os tabuleiros de {caminho}")
    print("=" * 60)
    with open(caminho) as f:
        tabuleiros = json.load(f)
    so_regras = 0
    for tabuleiro in tabuleiros:
        r = aplicar_motor(ler_json_frontend(tabuleiro))
        so_regras += r.resolvido
    print(f"{so_regras} de {len(tabuleiros)} tabuleiros são resolvidos só pelo motor determinístico.")


if __name__ == "__main__":
    exemplo_1()
    exemplo_2()
    if len(sys.argv) > 1:
        exemplo_3(sys.argv[1])
