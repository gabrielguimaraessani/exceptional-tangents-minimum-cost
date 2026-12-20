#!/usr/bin/env python3
"""check-h11. Enumera direções locais, sem usar a fórmula das raízes para formar padrões."""
from functools import cache
from itertools import product
from math import prod
from modelo import PRIMOS, sinal, tabela, numeros


def canonico(p, indices):
    # Girar o período preserva os espaçamentos. Comece em qualquer marca.
    return min(tuple(sorted((j-i) % p for j in indices)) for i in indices)


@cache
def padroes(p, caractere):
    saida = set()
    for a, b in product(range(p), repeat=2):
        if a == b == 0:
            continue
        for det in (-1, 1):
            # Uma origem basta, todas as outras diferem por translação.
            if b:
                c, d = det*pow(b, -1, p), 0
            else:
                c, d = 0, -det*pow(a, -1, p)
            assert (b*c-a*d) % p == det % p
            indices = [j for j in range(p) if
                       caractere*sinal((c+j*a)*(d+j*b), p) == -1]
            assert indices
            if a*b:
                assert 2*len(indices) == p-2+caractere*sinal(a*b, p)
            else:
                assert 2*len(indices) == p-1
            saida.add(canonico(p, indices))
    return tuple(sorted(saida))


@cache
def maximo(primos, sinais):
    w = prod(primos)
    possibilidades = [padroes(p, s) for p, s in zip(primos, sinais)]
    bases = [(w//p)*pow(w//p, -1, p) for p in primos]
    melhor = 0
    for locais in product(*possibilidades):
        # Os somandos CRT podem ser montados por primo antes do produto.
        somandos = [[x*b % w for x in padrao] for b, padrao in zip(bases, locais)]
        marcas = sorted(sum(t) % w for t in product(*somandos))
        assert marcas[0] == 0
        lacuna = max(y-x for x, y in zip(marcas, marcas[1:] + [w]))
        melhor = max(melhor, lacuna)
    return melhor


def main():
    vistos = set()
    for linha in tabela("espacamentos.csv"):
        w, mascara, bits, valor = numeros(linha, "W mascara assinatura_bits J")
        primos = tuple(p for i, p in enumerate(PRIMOS) if mascara & (1 << i))
        sinais = tuple(1 if bits & (1 << i) else -1 for i in range(len(PRIMOS))
                       if mascara & (1 << i))
        assert prod(primos) == w
        j = maximo(primos, sinais)
        assert j == valor and 1 <= j <= w, (primos, sinais, j, valor)
        if w in (35, 385):
            assert j == {35: 30, 385: 190}[w]
        if w == 5005:
            assert j == (585 if sinais[-1] == 1 else 680)
        assert (mascara, bits) not in vistos
        vistos.add((mascara, bits))
    assert vistos == set(product(range(1, 16), range(16)))
    print("ref-207 | todas as combinações de filtros e assinaturas conferidas")
    print("check-h11 | J(35)=30, J(385)=190")
    print("check-h11 | J(5005)=585 para caráter positivo em 13 e 680 para negativo")


if __name__ == "__main__":
    main()
