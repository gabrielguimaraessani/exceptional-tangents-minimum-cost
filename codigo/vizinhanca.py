#!/usr/bin/env python3
"""check-h10. Varredura integral dos onze casos de h=2 no controle de ref-209, §2."""
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from math import gcd, isqrt
from modelo import (PRIMOS, limites, teto, margem, extremos, maximais, numeros,
                    tabela, sinal)

W = 5005


def assinatura(x):
    return tuple(sinal(x, p) for p in PRIMOS)


def classes():
    grupos = defaultdict(list)
    for r in range(W):
        if gcd(r, W) == 1:
            grupos[assinatura(r)].append(r)
    return grupos


def buracos(n, h, t, grupos):
    lo, hi = limites(n)
    # Se todos os intervalos que começam em uma célula alcançam o fim
    # dela, a união nesse grupo é um intervalo. Checamos essa condição
    # em cada inserção. Uma célula inicial recortada pode ser mais curta.
    passo = isqrt(lo//t)
    quantidade = (hi-lo)//passo+1
    inicio = array("I", [hi+1])*quantidade
    fim = array("I", [0])*quantidade
    curtos = []
    for v in range(1, t+1):
        if gcd(v, W) != 1:
            continue
        residuos = grupos[tuple(-s for s in assinatura(n*v))]
        f = margem(v, h, hi)
        inf, sup = max(1, teto(v*lo*lo-f, n)), (v*hi*hi+f)//n
        for ciclo in range(inf//W, sup//W+1):
            base = W*ciclo
            i, j = bisect_left(residuos, inf-base), bisect_right(residuos, sup-base)
            for r in residuos[i:j]:
                u = base+r
                if gcd(u, v) != 1:
                    continue
                a, b = extremos(n, h, u, v)
                if a > hi or b < lo or b < a:
                    continue
                a, b = max(lo, a), min(b, hi)
                k = (a-lo)//passo
                if b < min(hi, lo+(k+1)*passo-1):
                    curtos.append((a, b))
                    continue
                if a < inicio[k]:
                    inicio[k] = a
                if b > fim[k]:
                    fim[k] = b
    # A fusão só usa pares de extremos. Os representantes originais
    # serão reenumerados nas lacunas, onde importam para a inclusão.
    from heapq import merge
    longos = ((a, b) for a, b in zip(inicio, fim) if a <= b)
    x = lo
    for a, b in merge(longos, sorted(curtos)):
        if a > x:
            yield x, a-1
        x = max(x, b+1)
    if x <= hi:
        yield x, hi


def multiplicidades(n, h, t, a, b):
    lo, hi = limites(n)
    lista = []
    # Uma única margem válida para todo v<=t e z na lacuna.
    f = margem(t, h, b)
    a2, b2 = a*a, b*b
    for v in range(1, t+1):
        u = (v*b2+f)//n
        piso = v*a2-f
        while u > 0 and u*n >= piso:
            if gcd(u, v) == 1:
                l, r = extremos(n, h, u, v)
                if l <= b and r >= a and l <= r:
                    # Teste de inclusão nos extremos do domínio inteiro.
                    lista.append((max(l, lo), min(r, hi), u, v))
            u -= 1
    eventos = Counter()
    for l, r, _, _ in maximais(lista):
        eventos[max(a, l)] += 1
        eventos[min(b, r)+1] -= 1
    atual = 0
    anterior = a
    for x in sorted(eventos):
        if x > anterior:
            assert atual >= 1
            yield anterior, x-1, atual
        atual += eventos[x]
        anterior = x
    assert anterior == b+1 and atual == 0


def main():
    grupos = classes()
    casos = [d for d in tabela("vizinhanca.csv") if int(d["h"]) == 2]
    assert len(casos) == 11
    com = 0
    for linha in casos:
        n, h, t, p, q = numeros(linha, "N h T p q")
        assert n == p*q and t == 45953 and assinatura(n) == (-1, -1, -1, 1)
        lacunas = list(buracos(n, h, t, grupos))
        partes = [trecho for a, b in lacunas for trecho in multiplicidades(n, h, t, a, b)]
        ambiguas = [(a, b, k) for a, b, k in partes if k >= 2]
        qtd = sum(b-a+1 for a, b, _ in ambiguas)
        componentes = sum(i == 0 or ambiguas[i-1][1]+1 < a
                          for i, (a, _, _) in enumerate(ambiguas))
        sem = sum(b-a+1 for a, b in lacunas)
        assert (len(lacunas), sem, qtd, componentes, max(k for _, _, k in partes)) == numeros(
            linha, "lacunas descobertos ambiguos componentes max_maximais"), n
        if n == 557256365412878017:
            assert ambiguas == [numeros(d, "lo hi maximais") for d in tabela("altas_posicoes.csv")
                                if numeros(d, "N h T") == (n, h, t)]
        com += qtd > 0
        print(f"check-h10 | N={n} | descobertos={sem} ambíguos={qtd}")
    assert com == 6
    print("check-h10 | 6 entradas com ambiguidade e 5 sem ambiguidade, mesma assinatura e teto")


if __name__ == "__main__":
    main()
