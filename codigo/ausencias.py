#!/usr/bin/env python3
"""Limites inferiores pontuais. Não lê as listas de coberturas positivas."""
from collections import Counter
from modelo import (N56 as N, T56 as T, H56 as H, aceita, cobre,
                    extremos, limites, maximais, no_ponto, numeros, sinal, tabela)


def privadas():
    # ref-202 e ref-195. A inexistência de outra tangente é mais forte que
    # a ausência de outra tangente admissível.
    pontos = [(numeros(d, "u v"), int(d["primeiro_inteiro_privado"]))
              for d in tabela("privadas.csv") if int(d["N"]) == N]
    assert len(set(t for t, _ in pontos)) == 50
    for par, z in pontos:
        assert list(no_ponto(N, H, T, z)) == [par]
    for w, minimo in ((5, 33), (35, 43)):
        assert sum(not aceita(N, *t, w) for t, _ in pontos) == minimo
        print(f"check-h3 | W={w} | 50 inteiros privados, {minimo} exceções privadas")
    for t, ancoras in [(50000, {(1, 1): 230088496, (2, 3): 187866470,
                                 (3, 5): 178225783, (1, 2): 162697136}),
                       (300000, {(1, 1): 230088496, (1, 2): 162697136})]:
        for par, z in ancoras.items():
            assert list(no_ponto(N, H, t, z)) == [par] and not aceita(N, *par, 35)
        print(f"check-h4 | T={t} | privadas excepcionais verificadas={list(ancoras)}")


def marcas():
    # ref-210. Se nenhuma admissível cobre a marca e nem a mais longa
    # das exceções chega à próxima, cada marca exige uma exceção distinta.
    inicio, fim = limites(N)
    anterior = fim+1
    linhas = list(tabela("marcas35.csv"))
    assert len(linhas) == 46
    for indice, linha in enumerate(linhas, 1):
        z, brutos, u, v, a, b = numeros(linha, "z brutos u v z_lo z_hi")
        assert int(linha["i"]) == indice and inicio <= z < anterior
        opcoes = []
        for x, y in no_ponto(N, H, T, z):
            assert not aceita(N, x, y, 35)
            l, r = extremos(N, H, x, y)
            opcoes.append((max(inicio, l), min(fim, r), x, y))
        assert len(opcoes) == brutos and (a, b, u, v) in opcoes
        assert {(l, r) for l, r, _, _ in maximais(opcoes)} == {(a, b)}
        anterior = min(l for l, *_ in opcoes)
    print("check-h3 | W=35 | 46 marcas sem admissível, nenhum bloco cobre duas, "
          "um intervalo maximal por marca")


def teto_critico():
    z = 230088496
    assert z == limites(N)[1]
    assert not any(aceita(N, u, v, 35) for u, v in no_ponto(N, H, 871803, z))
    assert aceita(N, 871803, 871804, 35) and cobre(N, H, 871803, 871804, z)
    print(f"check-h4 | z={z} | nenhuma admissível com v<=871803 | 871803/871804 cobre")


def escala():
    # ref-209, §2. A enumeração percorre todos os denominadores em cada uma
    # das posições indicadas e nas duas posições exteriores adjacentes.
    n, h, t = 557256365412878017, 2, 45953
    assert n == 681454517*817745501 and n > h*h*720**6
    assert sinal(n, 13) == 1
    # (T-2) é o teto inteiro de 2(2N)^(1/4)/sqrt(h).
    assert (t-3)**4*h*h < 32*n <= (t-2)**4*h*h
    a, b = 529929793, 529929795
    for z in range(a-1, b+2):
        pares = list(no_ponto(n, h, t, z))
        validas = [p for p in pares if aceita(n, *p, 5005)]
        if z == a-1 or z == b+1:
            vizinho = (5816, 11541) if z == a-1 else (17443, 34613)
            assert vizinho in validas
            continue
        assert not validas
        lista = [(*extremos(n, h, u, v), u, v) for u, v in pares]
        lo, hi = limites(n)
        assert all(lo <= x <= z <= y <= hi for x, y, _, _ in lista)
        maiores = {(u, v) for _, _, u, v in maximais(lista)}
        assert maiores == {(64, 127), (511, 1014), (575, 1141), (639, 1268)}
        if z == (a+b)//2:
            falhas = Counter(sum(sinal(n*u*v, p) != -1 for p in (5, 7, 11, 13))
                             for u, v in pares)
            assert len(pares) == 608 and falhas == {1: 99, 2: 204, 3: 224, 4: 81}
            print(f"check-h10 | z={z} | {len(pares)} pares, falhas={dict(sorted(falhas.items()))}")
    print(f"check-h10/check-h11 | V>720 | {a} a {b} ambíguos, 4 maximais, vizinhos cobertos")


if __name__ == "__main__":
    privadas()
    marcas()
    teto_critico()
    escala()
