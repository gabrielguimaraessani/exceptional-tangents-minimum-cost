#!/usr/bin/env python3
"""check-h5 e reparo de check-h6, para os contraexemplos de ref-197 e ref-203.

Implementação independente em inteiros do conjunto de índices descrito em
ref-197 e na especificação dos alvos em familias.c. Não importa código histórico.
"""
from math import gcd, isqrt
from modelo import aceita, cobre, extremos, limites, no_ponto


def quociente(a, b):
    """Truncamento em direção a zero, inclusive para o lado negativo do leque."""
    return a//b if a >= 0 else -((-a)//b)


def convergentes(z, n, t):
    a, b, c, d = 0, 1, 1, 0
    r, s = z*z, n
    while s:
        k, resto = divmod(r, s)
        a, c = c, a+k*c
        b, d = d, b+k*d
        if d > t:
            break
        if c:
            yield c, d, a, b
        r, s = s, resto


def indices(centros, raio, ultimo):
    # União dos intervalos em m, sem testar repetidamente a mesma posição.
    proximo = 0
    for centro in sorted(set(centros)):
        a = max(proximo, centro-raio)
        b = min(ultimo, centro+raio)
        if a <= b:
            yield from range(a, b+1)
            proximo = b+1


def leque(n, z, t, w, escala, largo):
    raio = w if largo else (5 if w == 35 else 2)
    for a, b, c, d in convergentes(z, n, t):
        yield a, b
        erro = abs(b*z*z-a*n)
        alvo = min(t, n//erro) if erro else t
        escalas = [escala//(2*b)] + [i*escala//b for i in (1, 2, 4, 8)]
        for j in range(1, (7 if largo else 3)+1):
            for sinal in (-1, 1):
                deslocamento = sinal*j*d
                ultimo = quociente(t-deslocamento, b)
                centro = quociente(j*alvo-deslocamento, b)
                centros = escalas + [1, ultimo, centro, quociente(centro, 2),
                                      quociente(3*centro, 2)]
                for m in indices(centros, raio, ultimo):
                    if gcd(m, j) != 1:
                        continue
                    u, v = m*a+sinal*j*c, m*b+deslocamento
                    if u > 0 and 1 <= v <= t:
                        yield u, v


def escala_inteira(n, h):
    meta = isqrt(n)//h
    r = 0
    while (r+1)**3 <= meta:
        r += 1
    return r


def escolha(n, h, t, w, z, escala):
    visitados = set()
    aprovadas, restantes = [], []
    for largo in (False, True):
        for u, v in leque(n, z, t, w, escala, largo):
            if (u, v) in visitados:
                continue
            visitados.add((u, v))
            if cobre(n, h, u, v, z):
                lista = aprovadas if aceita(n, u, v, w) else restantes
                lista.append((extremos(n, h, u, v)[0], v, u))
        if aprovadas:
            return min(aprovadas), False
    assert restantes
    return min(restantes), True


def percorrer(n, h, t, w, reparar):
    escala = escala_inteira(n, h)
    inicio, z = limites(n)
    blocos, excecoes, marcas = 0, [], []
    while z >= inicio:
        (a, v, u), falha = escolha(n, h, t, w, z, escala)
        if reparar and falha:
            pares = list(no_ponto(n, h, t, z))
            limpos = [p for p in pares if aceita(n, *p, w)]
            a, v, u = min((extremos(n, h, x, y)[0], y, x) for x, y in limpos or pares)
            falha = not limpos
            if falha:
                # a é a menor borda de todos os pares que cobrem esta marca.
                assert not marcas or z < marcas[-1]
                marcas.append(a)
        assert 1 <= v <= t and gcd(u, v) == 1 and cobre(n, h, u, v, z)
        if falha:
            excecoes.append((z, u, v))
        blocos += 1
        z = a-1
    return blocos, excecoes


def main():
    n, outro = 13498327551799, 254521463409977
    esperados = [(n, 16, 4568, 35, 1316, 4, 3, (2845871, 3, 5)),
                 (n, 64, 13963, 35, 562, 0, 0, None),
                 (n, 64, 14000, 35, 543, 1, 0, (3674007, 1, 1)),
                 (outro, 8, 3361, 5, 3806, 22, 21, (14269784, 4, 5))]
    for numero, h, t, w, total, e, minimo, perdida in esperados:
        b, local = percorrer(numero, h, t, w, False)
        assert (b, len(local)) == (total, e), (numero, h, t, b, local)
        if perdida:
            assert perdida in local
        _, otimas = percorrer(numero, h, t, w, True) if e else (b, local)
        assert len(otimas) == minimo
        print(f"check-h5 | N={numero} h={h} T={t} W={w} | blocos locais={b}, "
              f"exceções locais={len(local)}, mínimo certificado={len(otimas)}")
    z = 2845871
    encontradas = [(u, v) for u, v in no_ponto(n, 16, 4568, z) if aceita(n, u, v, 35)]
    assert encontradas == [(2551, 4252), (2584, 4307), (2614, 4357), (2626, 4377)]
    assert all(5*u-3*v == -1 for u, v in encontradas)
    for largo in (False, True):
        local = set(leque(n, z, 4568, 35, escala_inteira(n, 16), largo))
        assert local.isdisjoint(encontradas)
    print(f"check-h5 | z={z} | admissíveis perdidas={encontradas}")
    z = isqrt(n)
    assert not any(aceita(n, u, v, 35) for u, v in no_ponto(n, 64, 13963-1, z))
    assert extremos(outro, 8, 2629, 3286) == (14269784, 14270199)
    assert aceita(outro, 2629, 3286, 5)
    print("check-h5 | primeiro teto sem exceções=13963 no caso h=64 | borda 2629/3286 confirmada")


if __name__ == "__main__":
    main()
