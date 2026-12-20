#!/usr/bin/env python3
"""Controles pequenos de check-h3, check-h6–check-h7, check-h10 e check-h12 por incidência em cada inteiro."""
from itertools import product
from math import gcd, isqrt
from modelo import (PRIMOS, aceita, candidatos, limites, numeros, sinal, tabela,
                    teto)


def direta(n, h, t, filtros):
    """Não usa as raízes dos blocos nem a margem (5) na enumeração direta."""
    lo, hi = limites(n)
    assert h+2 < hi
    validos = []
    consulta = {w: [0]*(hi-lo+1) for w in filtros}
    primitivos = {w: [0]*(hi-lo+1) for w in filtros}
    # u >= 4v implica G >= v sqrt(N), pois z<=sqrt(N).
    for v in range(1, t+1):
        for u in range(1, 4*v):
            d = 4*n*u*v
            s0 = isqrt(d-1)+1
            if (s0-u-v) % 2:
                s0 += 1
            dentro, cone = [], []
            for z in range(lo, hi+1):
                f = v*z*z+u*n
                if f <= (s0+h)*z:
                    dentro.append(z)
                s = teto(f, z)
                s += (u+v-s) % 2
                if (s-h-2)**2+1 <= d:
                    cone.append(z)
            assert dentro == cone
            if not dentro:
                continue
            a, b = dentro[0], dentro[-1]
            assert dentro == list(range(a, b+1))
            g = gcd(u, v)
            if g == 1:
                validos.append((a, b, u, v))
            for w in filtros:
                if not aceita(n, u, v, w):
                    continue
                assert aceita(n, u//g, v//g, w)
                # A condição de cone para um par de pontos usa o máximo
                # dos dois s mínimos. Uma linha de bits testa todos os y.
                todos = ((1 << (b-a+1))-1) << (a-lo)
                for z in dentro:
                    consulta[w][z-lo] |= todos
                    if g == 1:
                        primitivos[w][z-lo] |= todos
    assert consulta == primitivos
    assert sorted(validos) == sorted(candidatos(n, h, t, lo, hi))
    return {z: [i for i in validos if i[0] <= z <= i[1]] for z in range(lo, hi+1)}


def dinamica(por_z, custo):
    """Outra recorrência, com um estado por posição e sem eliminar contidos."""
    inicial = min(por_z)-1
    zero = tuple(0 for _ in custo(por_z[inicial+1][0]))
    otimo = {inicial: zero}
    for z in sorted(por_z):
        otimo[z] = min(tuple(a+b for a, b in zip(otimo[i[0]-1], custo(i))) for i in por_z[z])
    return otimo[max(por_z)]


def camadas(por_z, n, w):
    def admissivel(i):
        return aceita(n, *i[2:], w)

    def cobrir(excecoes):
        usados = 0
        z = max(por_z)
        while z >= min(por_z):
            alcances = [i[0] for i in por_z[z] if admissivel(i) or i in excecoes]
            if not alcances:
                return None
            z = min(alcances)-1
            usados += 1
        return usados

    z = max(por_z)
    opcoes, fixadas, marcas = [], [], []
    while z >= min(por_z):
        livres = [i for i in por_z[z] if admissivel(i)]
        if not livres:
            marcas.append(z)
            opcoes.append(por_z[z])
            fixadas.append(min(por_z[z]))
        z = min(livres or por_z[z])[0]-1
    # Pequeno o bastante para percorrer o produto sem poda por contenção.
    conjunto = min(b for escolha in product(*opcoes) if (b := cobrir(escolha)) is not None)
    return marcas, cobrir(fixadas), conjunto


def ambiguidade(por_z, n, w):
    sem = ambiguos = 0
    for opcoes in por_z.values():
        if any(aceita(n, u, v, w) for _, _, u, v in opcoes):
            continue
        sem += 1
        # Se o par de extremos da união não ocorre, não há um máximo único.
        menor = min(i[0] for i in opcoes)
        maior = max(i[1] for i in opcoes)
        ambiguos += not any((a, b) == (menor, maior) for a, b, *_ in opcoes)
    return sem, ambiguos


def main():
    n = 222473
    por_z = direta(n, 4, 28, (1, 5, 35))
    assert dinamica(por_z, lambda i: (not aceita(n, *i[2:], 35), 1)) == (2, 5)
    assert camadas(por_z, n, 35) == ([365, 336], 7, 5)
    for d in tabela("marcas_pequeno.csv"):
        z, u, v, a, b = numeros(d, "z u v z_lo z_hi")
        assert (a, b, u, v) in por_z[z]
    print("check-h7 | N=222473 | marcas 365,336 | E*=2 | fixadas=7 | ótimo conjunto=5")

    n, h, t = 965137, 8, 29
    por_z = direta(n, h, t, (1, 5, 35, 385, 5005))
    for d in tabela("dominio.csv.gz"):
        if numeros(d, "N h T") != (n, h, t):
            continue
        w = int(d["W"])
        sem, amb = ambiguidade(por_z, n, w)
        e, b = dinamica(por_z, lambda i: (not aceita(n, *i[2:], w), 1))
        assert (sem, amb, e, b) == numeros(d, "sem_admissivel ambiguos E_global B_global")
        print(f"check-h10 | N={n} W={w} | sem admissível={sem} ambíguos={amb} (E,B)=({e},{b})")

    def custos(i):
        u, v = i[2:]
        falhas = sum(sinal(n*u*v, p) != -1 for p in PRIMOS)
        return int(falhas > 0), 1, int(falhas >= 2)

    alvo = next(d for d in tabela("relaxacao.csv.gz") if numeros(d, "N h T j") == (n, h, t, 1))
    for ordem, campos in [((0, 1, 2), "E1 B1 S1"), ((0, 2, 1), "E2 S2 B2"),
                          ((2, 0, 1), "S3 E3 B3")]:
        assert dinamica(por_z, lambda i: tuple(custos(i)[j] for j in ordem)) == numeros(alvo, campos)
    print("check-h12 | três ordens de custo conferidas em cada inteiro da entrada pequena")
    print("check-h6 | decisão do cone com e sem primitividade coincide para todos os pares de pontos")

    # ref-201, menor caso da série de âncoras. Enumera intervalos e expande
    # diretamente os seus inteiros, inclusive os que não são inícios de passo.
    n = 3156573011
    lo, hi = limites(n)
    por_z = {z: [] for z in range(lo, hi+1)}
    todos = list(candidatos(n, 64, 73, lo, hi))
    for item in todos:
        for z in range(item[0], item[1]+1):
            por_z[z].append(item)
    privados = {l[0] for l in por_z.values() if len(l) == 1}
    for d in tabela("ancoras.csv"):
        if int(d["N"]) != n:
            continue
        w = int(d["W"])
        e, b = dinamica(por_z, lambda i: (not aceita(n, *i[2:], w), 1))
        assert (len(todos), len(privados), e, b) == numeros(
            d, "tangentes_relevantes tangentes_indispensaveis minimo_global_de_excecoes "
               "blocos_com_excecoes_escolhidas")
        print(f"check-h3 | N={n} W={w} | E*={e} B*={b}")


if __name__ == "__main__":
    main()
