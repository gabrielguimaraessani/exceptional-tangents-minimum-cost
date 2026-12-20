#!/usr/bin/env python3
"""check-m12–check-m14. Enumeração de bordas fixas, imagem de unidades e despacho escalar."""
from collections import Counter, defaultdict
from functools import cache
from math import gcd, isqrt
from modelo import N56 as N, T56 as T, limites, tabela, teto, numeros, sinal

FATORES = {35: (5, 7), 1225: (25, 49), 48: (16, 3),
           1680: (16, 3, 5, 7), 58800: (16, 3, 25, 49)}
SINAIS = ("++", "+-", "-+", "--", "livre")
L = 33


def janela(n, a, b, u, v):
    # Arredondar H para a paridade é monótono. Pode-se arredondar cada
    # valor antes de tirar o mínimo, sem armazenar frações.
    k = isqrt((u*n)//v)
    pontos = {a, b, max(a, min(k, b)), max(a, min(k+1, b))}
    minimos = [v*z + teto(u*n, z) for z in pontos]
    m = min(minimos)
    s = m + (u+v-m) % 2
    fim = max(v*z+(u*n)//z for z in (a, b))
    return s, max(0, (fim-s)//2+1)


def filtro(u, v, regra):
    if regra == 4:
        return True
    return all(sinal(N*u*v, p) == (1 if s == "+" else -1)
               for p, s in zip((5, 7), SINAIS[regra]))


def solucoes(a, b, regra):
    """Enumera todos os pares permitidos pela amplitude nas duas bordas."""
    assert a < b
    m, altura = (a+b)//2, 2*(L+1)
    q = (m-a)*(b-m)
    vmax = min(T, (altura*m-1)//q) if q else T
    ab = a*b
    margem = (altura*ab-1)//(b-a)
    for v in range(1, vmax+1):
        # Maior numerador sob a restrição e descida até o outro extremo.
        u = (v*ab+margem)//N
        piso = v*ab-margem
        while u > 0 and u*N >= piso:
            if gcd(u, v) == 1 and filtro(u, v, regra) and janela(N, a, b, u, v)[1] <= L:
                yield u, v
            u -= 1


@cache
def imagem(m, un, v):
    return frozenset((v*x+un*pow(x, -1, m)) % m for x in range(1, m) if gcd(x, m) == 1)


@cache
def periodo(m, un, v, s):
    comprimento = m // gcd(m, 2)
    permitidos = imagem(m, un, v)
    bits = sum(1 << r for r in range(comprimento) if (s+2*r) % m in permitidos)
    return bits, comprimento


def mascara(n, u, v, s, k, modulo):
    resultado = (1 << k)-1
    for m in FATORES[modulo]:
        assert gcd(n, m) == 1
        padrao, comprimento = periodo(m, u*n % m, v % m, s % m)
        # Duplicação de períodos inteiros. O corte do prefixo é feito por &.
        while comprimento < k:
            padrao |= padrao << comprimento
            comprimento *= 2
        resultado &= padrao
    return resultado


def testar_divisor(n, a, b, u, v, altura):
    d = altura*altura-4*n*u*v
    if d >= 0 and isqrt(d)**2 == d:
        for numerador in (altura-isqrt(d), altura+isqrt(d)):
            x, resto = divmod(numerador, 2*v)
            if resto == 0 and a <= x <= b and 1 < x < n and n % x == 0:
                return x
    return None


def percursos():
    metas = {d["sinais"]: d for d in tabela("contagens.csv")}
    livres = []
    contagem, formas = defaultdict(Counter), defaultdict(set)
    topo = {i: limites(N)[1] for i in range(len(SINAIS))}
    inicio = limites(N)[0]
    for d in tabela("moveis.csv.gz"):
        regra, a, b, u, v, s, k = numeros(d, "filtro lo hi a b S K")
        assert inicio <= a < b == topo[regra] and 1 <= v <= T and u >= 1
        assert gcd(u, v) == 1 and filtro(u, v, regra)
        assert janela(N, a, b, u, v) == (s, k) and k <= L
        if a > inicio:
            assert next(solucoes(a-1, b, regra), None) is None, (regra, a, b)
        topo[regra] = a-1
        if regra == 4:
            assert list(solucoes(a, b, regra)) == [(u, v)], (a, b, u, v)
            livres.append((N, a, b, u, v, s, k))
        c = contagem[regra]
        c["blocos"] += 1
        c["camadas"] += k
        for m in (35, 1225):
            bits = mascara(N, u, v, s, k, m)
            c[f"vivas_{m}"] += bits.bit_count()
            c[f"vazios_{m}"] += not bits
            if bits:
                # Tirar os zeros iniciais equivale a subtrair o índice mínimo.
                formas[regra, m].add(bits // (bits & -bits))
            if m == 35:
                basica = bits
            else:
                assert bits & ~basica == 0
    for i, nome in enumerate(SINAIS):
        assert topo[i] == inicio-1
        c = contagem[i]
        for m in (35, 1225):
            c[f"mascaras_{m}"] = len(formas[i, m])
            c[f"soma_graus_{m}"] = sum(f.bit_count() for f in formas[i, m])
        for campo, valor in c.items():
            assert valor == int(metas[nome][campo]), (nome, campo, valor)
        print(f"check-m12 | {nome} | B={c['blocos']} | vivas 35/1225="
              f"{c['vivas_35']}/{c['vivas_1225']} | formatos="
              f"{c['mascaras_35']}/{c['mascaras_1225']}")
    assert len(livres) == 3603
    for d in tabela("minimos_locais.csv"):
        m = 58800 if d["modulos"] == "48x1225" else int(d["modulos"])
        vivas = sum(mascara(n, u, v, s, k, m).bit_count() for n, a, b, u, v, s, k in livres)
        assert (3603, 3603, vivas, vivas, 0) == numeros(
            d, "faixas pares_admissiveis antes depois trocas")
    print("check-m13 | 3603 faixas livres com par primitivo único | extensões dos cinco percursos testadas")
    return livres


def despachar(blocos, modulo):
    estados = Counter()
    acerto, testes = None, 0
    for i, (n, a, b, u, v, s, k) in enumerate(blocos, 1):
        mask = mascara(n, u, v, s, k, modulo)
        m = mask.bit_count()
        estados["blocos"] += 1
        estados["camadas"] += k
        estados["vivas"] += m
        estados[("zero", "uma", "duas", "arvore")[min(3, m)]] += 1
        if m <= 2 and acerto is None:
            while mask:
                r = (mask & -mask).bit_length()-1
                mask &= mask-1
                testes += 1
                p = testar_divisor(n, a, b, u, v, s+2*r)
                if p:
                    acerto = (p, i, testes)
                    break
    return estados, acerto


def main():
    series = {"referencia": percursos()}
    for row in tabela("pacotes_inferiores.csv.gz"):
        n, a, b, u, v, s, k, limite = numeros(row, "N lo hi a b S K L")
        assert gcd(u, v) == 1 and 0 <= k <= limite and janela(n, a, b, u, v) == (s, k)
        series.setdefault(row["serie"], []).append((n, a, b, u, v, s, k))
    metas = {(row["serie"], int(row["modulo"])): row for row in tabela("despacho.csv")}
    assert set(metas) == {(nome, m) for nome in series for m in (48, 1680, 58800)}
    for nome, blocos in series.items():
        n = blocos[0][0]
        inicio, z = limites(n)
        for numero, a, b, *_ in blocos:
            assert n == numero and inicio <= a <= b == z
            z = a-1
        assert z == inicio-1
        for m in (48, 1680, 58800):
            meta = metas[nome, m]
            assert int(meta["N"]) == n
            contagens, achado = despachar(blocos, m)
            for campo in "blocos camadas vivas zero uma duas arvore".split():
                assert int(meta[campo]) == contagens[campo], (nome, m, campo, contagens)
            esperado = (numeros(meta, "divisor_pre_arvore bloco_do_acerto testes_ate_acerto")
                        if meta["divisor_pre_arvore"] else None)
            assert achado == esperado, (nome, m, achado)
            if nome == "referencia":
                classes = tuple(contagens[c] for c in ("zero", "uma", "duas", "arvore"))
                print(f"check-m14 | M={m} | {contagens['vivas']}/{contagens['camadas']} "
                      f"| classes={classes} | (divisor, bloco, testes)={achado}")
    print("check-m14 | todas as linhas de ref-83, inclusive os cinco traçados adicionais, conferidas")


if __name__ == "__main__":
    main()
