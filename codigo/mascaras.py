#!/usr/bin/env python3
"""check-m3, check-m4, check-m10–check-m12. Testes diretos dos índices e das imagens locais."""
from functools import cache
from itertools import count
from math import gcd
from modelo import N56 as N, PRIMOS, sinal, numeros, tabela
from moveis import imagem, mascara


@cache
def seguinte(l, w):
    expoentes = (j for j in count() if gcd(j, w) == 1)
    for _ in range(l):
        next(expoentes)
    return next(expoentes)


def translacoes(conjunto, m):
    return [frozenset((x+j) % m for x in conjunto) for j in range(m)]


def universais():
    linhas = list(tabela("esparsas.csv"))
    assert len(linhas) == 504
    for d in linhas:
        n, l, w, fim, fase, capturas = numeros(d, "N L W proximo_expoente fase_max blocos_fator")
        assert gcd(n, w) == 1 and fim == seguinte(l, w) and 0 <= fase < w and capturas > 0
    assert seguinte(129, 35) == 188 and seguinte(129, 35)-35 == 153
    for w in {int(d["W"]) for d in linhas if int(d["W"]) > 1}:
        assert imagem(w, w*N % w, (w+1) % w) == {j for j in range(w) if gcd(j, w) == 1}
    print("check-m3 | ref-191, 504 linhas | expoente seguinte e faixa de fases conferidos")
    print("check-m3 | W=35 L=129 | D_L=188, r garantido até 153, testemunha (W,W+1) verificada")


def formatos():
    for p in PRIMOS:
        for c in range(1, p):
            if sinal(c, p) != -1:
                continue
            for s in (2, 4, 6, 8, 12, 24):
                possiveis = {x*pow(s, -1, p) % p for x in imagem(p, c, 1)}
                ausentes = set(range(p))-possiveis
                assert any((x+1) % p in ausentes for x in ausentes)
    molde = {x for x in range(35) if x % 5 in (0, 1, 2) and x % 7 in (0, 1, 2, 4)}
    duas = {x for x in range(35) if x % 5 not in (0, 1) and x % 7 not in (0, 1)}
    assert len(duas) == 15 and len(molde) == 12
    assert sum(x % 35 in molde for x in range(67)) == 23
    formas = set()
    for c in range(35):
        if sinal(c, 5) == sinal(c, 7) == -1:
            indices = {x*pow(2, -1, 35) % 35 for x in imagem(35, c, 1)}
            alternativas = translacoes(indices, 35)
            assert len(indices) == 6 and any(s <= molde for s in alternativas)
            assert any(s <= duas for s in alternativas)
            formas.add(min(tuple(sorted(s)) for s in alternativas))
    assert len(formas) == 6
    grupos = set()
    for linha in tabela("coroa_a.csv.gz"):
        w, u, v, s, e = numeros(linha, "W u v S0 excecao")
        if w == 35 and not e:
            grupos.add(mascara(N, u, v, s, 33, w))
    assert len(grupos) == 210 and sum(m.bit_count() for m in grupos) == 1188
    print("check-m4 | W=35 | 15 classes por duas omissões, 6 formatos exatos de 6 classes")
    print("check-m4/check-m11 | máscara de 12 classes, grau 23 até 66 | 210 máscaras da coroa A")


def potencia():
    for p in (3, *PRIMOS):
        for e in (1, 2, 3):
            m = p**e
            unidades = {x for x in range(m) if gcd(x, m) == 1}
            assert imagem(m, p % m, 1) == imagem(m, 1, p % m) == unidades
            for c in range(1, p):
                chi = sinal(c, p)
                if e == 1:
                    esperado = (p+chi)//2
                elif chi == -1:
                    esperado = (p-1)*p**(e-1)//2
                else:
                    q = p**(e-2)
                    esperado = (p-3)*p**(e-1)//2+2*len({(x*x) % q for x in range(q)})
                assert len(imagem(m, c, 1)) == esperado
    for alvo, simples, duplo in ((1, 12, 112), (-1, 6, 210)):
        for c in range(1, 35):
            if sinal(c, 5) == sinal(c, 7) == alvo:
                assert len(imagem(35, c, 1)) == simples and len(imagem(1225, c, 1)) == duplo
    print("check-m12 | imagens locais em potências ímpares | (++) 12/35 a 112/1225, "
          "(--) 6/35 a 210/1225")


def limpas():
    moldes = {1: {2, 14}, 13: {2, 14}, 3: {4, 12}, 11: {4, 12},
              5: {6, 10}, 9: {6, 10}, 7: {0, 8}, 15: {0, 8}}
    mascara8 = {0, 2, 4}
    distancias = set()
    for c, alvos in moldes.items():
        assert imagem(16, c, 1) == alvos
        for s0 in range(0, 16, 2):
            conjunto = {r for r in range(8) if (s0+2*r) % 16 in alvos}
            a, b = sorted(conjunto)
            distancias.add(min(b-a, 8+a-b))
            j = next(j for j, s in enumerate(translacoes(conjunto, 8)) if s <= mascara8)
            for r in range(33):
                if r % 8 in conjunto:
                    assert r+j <= 39 and (r+j) % 8 in mascara8
    assert distancias == {2, 4} and sum(y % 8 in mascara8 for y in range(40)) == 15
    # ref-204, tabela e exemplos. Varredura direta do módulo inteiro.
    n, m = 3308799957117667, 18480
    quadrados = {x*x % m for x in range(m)}
    for u, v, disc, efetiva in [(77, 41, 1848, 720), (43, 23, 120, 60), (66, 35, 9240, 3840)]:
        indice = {s for s in range((u+v) % 2, m, 2) if (s*s-4*n*u*v) % m in quadrados}
        valores = imagem(m, u*n % m, v)
        assert valores <= indice and (len(indice), len(valores)) == (disc, efetiva)
    print("check-m10 | mod 16, distâncias 2 e 4, 15 expoentes até 39 | mod 18480 conferido")


def distinguir():
    # g=2 de ref-186, usado aqui como controle explícito na entrada N56.
    # Para listas não densas testamos também diferenças que podem não ocorrer.
    for passo, limite in ((2, 66), (2, 39), (24, seguinte(129, 35)-1)):
        beta = pow(2, passo, N)
        assert gcd(beta, N) == 1
        assert all(gcd(pow(beta, j, N)-1, N) == 1 for j in range(1, limite+1))
    print("check-m3/check-m4/check-m10 | N56, g=2 | diferenças até 66 e 39 em base g², até D_L-1 em base g^24")


if __name__ == "__main__":
    universais()
    formatos()
    potencia()
    limpas()
    distinguir()
