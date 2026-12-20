#!/usr/bin/env python3
"""Certificados positivos de check-h3, check-h4, check-h7, check-h12 e do percurso da coroa A."""
from collections import defaultdict
from math import gcd
from modelo import (N56 as N, T56 as T, H56 as H, aceita, cobre, custo_residual,
                    extremos, limites, numeros, origem, tabela)


def testar(n, h, t, w, u, v, z):
    assert 1 <= v <= t and u > 0 and gcd(u, v) == 1
    assert cobre(n, h, u, v, z), (t, w, u, v, z)
    a, b = extremos(n, h, u, v)
    assert a <= z <= b and cobre(n, h, u, v, a) and cobre(n, h, u, v, b)
    assert not cobre(n, h, u, v, a-1) and not cobre(n, h, u, v, b+1)
    return a, b, int(not aceita(n, u, v, w))


def grupos(nome, campos):
    por_chave = defaultdict(list)
    for linha in tabela(nome):
        por_chave[tuple(linha[c] for c in campos.split())].append(linha)
    return por_chave


def trilhas():
    # ref-193 e blocos.csv junto a ref-186 registram a borda geométrica antes do recorte.
    esperados = {
        "tetos.csv.gz": {4512: (8360, 46), 50000: (8739, 4), 300000: (8810, 2),
                         1500000: (8870, 0), 871804: (8868, 0)},
        "coroa_a.csv.gz": {1: (3774, 0), 5: (6009, 33), 35: (8360, 46)}}
    for nome, campo, atual in (("tetos.csv.gz", "teto", "z"),
                               ("coroa_a.csv.gz", "W", "inicio")):
        listas = grupos(nome, campo)
        assert {int(k[0]) for k in listas} == set(esperados[nome])
        for (chave,), linhas in listas.items():
            valor = int(chave)
            t, w = (valor, 35) if campo == "teto" else (T, valor)
            inicio, z = limites(N)
            exc = 0
            for linha in linhas:
                u, v, s0, esquerda, excecao = numeros(linha, "u v S0 esquerda excecao")
                assert z >= inicio and z == int(linha[atual])
                a, _, e = testar(N, H, t, w, u, v, z)
                assert (origem(N, u, v), a, e) == (s0, esquerda, excecao)
                exc += e
                z = a-1
            assert z < inicio and (len(linhas), exc) == esperados[nome][valor]
            print(f"{nome} | T={t} W={w} | B={len(linhas)} E={exc} | faixa coberta")


def otimo():
    # ref-210. Os extremos da lista foram recortados à faixa.
    for nome, n, h, t, meta in (("pequeno.csv", 222473, 4, 28, (2, 7, 7, 5)),
                                 ("otimo35.csv.gz", N, H, T, (46, 8065, 7821, 7821))):
        listas = grupos(nome, "modo")
        assert set(listas) == {("prioridade",), ("fixadas",), ("otimo",)}
        for modo, blocos in zip(("prioridade", "fixadas", "otimo"), meta[1:]):
            linhas = listas[modo,]
            inicio, fim = limites(n)
            z, exc = fim, 0
            for i, linha in enumerate(linhas, 1):
                u, v, ordem = numeros(linha, "u v ordem")
                assert i == ordem and z >= inicio
                a, b, e = testar(n, h, t, 35, u, v, z)
                assert (max(a, inicio), min(b, fim), e) == numeros(
                    linha, "z_lo z_hi excepcional")
                z = a-1
                exc += e
            assert z < inicio and exc == meta[0] and len(linhas) == blocos
            print(f"{nome} | {modo} | (E,B)=({exc},{blocos}) | faixa coberta")


def camadas():
    metas = {(1, 0): (12321, 12124), (19, 10): (12804, 10755), (0, 1): (14243, 9593)}
    listas = grupos("camadas.csv.gz", "peso_bloco peso_camada")
    assert len(listas) == len(metas)
    for chave, linhas in listas.items():
        pesos = tuple(map(int, chave))
        inicio, z = limites(N)
        exc = carga = 0
        for linha in linhas:
            u, v, e, r = numeros(linha, "u v exc vivas")
            assert z >= inicio
            a, _, falha = testar(N, H, T, 5005, u, v, z)
            assert falha == e and r == custo_residual(N, H, u, v)
            exc += e
            carga += r
            z = a-1
        assert z < inicio and exc == 456 and (len(linhas), carga) == metas[pesos]
        print(f"ref-205 | pesos {pesos} | (E,B,C)=({exc},{len(linhas)},{carga}) | faixa coberta")


if __name__ == "__main__":
    trilhas()
    otimo()
    camadas()
