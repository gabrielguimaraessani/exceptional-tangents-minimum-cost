"""Aritmética comum aos verificadores. Equações (1), (5), (6) do manuscrito."""
import csv
import gzip
from math import gcd, isqrt
from pathlib import Path

if not __debug__:
    raise SystemExit("Os verificadores exigem Python sem -O ou -OO.")

DADOS = Path(__file__).resolve().parents[1] / "dados"
# Benchmark instance N_56 and companion certificate inputs.
N56, H56, T56 = 52940715996878791, 64, 4512
PRIMOS = (5, 7, 11, 13)


def tabela(nome):
    abrir = gzip.open if nome.endswith(".gz") else open
    with abrir(DADOS / nome, mode="rt", encoding="utf-8", newline="") as entrada:
        yield from csv.DictReader(entrada)


def numeros(linha, campos):
    return tuple(int(linha[c]) for c in campos.split())


def teto(a, b):
    return -(-a // b)


def raiz_acima(n):
    return isqrt(n - 1) + 1 if n else 0


def limites(n):
    return raiz_acima((n + 1) // 2), isqrt(n)


def sinal(a, p):
    r = pow(a, (p - 1) // 2, p)
    return -1 if r == p - 1 else r


def aceita(n, u, v, w):
    # O universo de filtros destes ensaios é o dos divisores de 5005.
    assert w > 0 and 5005 % w == 0
    return all(sinal(n*u*v, p) == -1 for p in PRIMOS if w % p == 0)


def origem(n, u, v):
    s = raiz_acima(4*n*u*v)
    return s + (u + v - s) % 2


def extremos(n, h, u, v):
    """Extremos antes do recorte, incluindo o caso de discriminante quadrado."""
    s = origem(n, u, v) + h
    d = isqrt(s*s - 4*n*u*v)
    return teto(s - d, 2*v), (s + d) // (2*v)


def cobre(n, h, u, v, z):
    return v*z*z + u*n <= (origem(n, u, v) + h)*z


def margem(v, h, z):
    return 2*z*raiz_acima(v*(h+2)*z) + (h+2)*z


def candidatos(n, h, t, lo, hi):
    """Pares primitivos cobrindo algum inteiro em [lo, hi], com recorte."""
    for v in range(1, t+1):
        f = margem(v, h, hi)
        u0 = max(1, teto(v*lo*lo - f, n))
        u1 = (v*hi*hi + f) // n
        for u in range(u0, u1+1):
            if gcd(u, v) != 1:
                continue
            a, b = extremos(n, h, u, v)
            if a <= hi and b >= lo and a <= b:
                yield max(a, lo), min(b, hi), u, v


def no_ponto(n, h, t, z):
    """Usa a restrição necessária (5) e testa (1) sem calcular raízes do bloco."""
    for v in range(1, t+1):
        f = margem(v, h, z)
        meio = v*z*z
        for u in range(max(1, teto(meio-f, n)), (meio+f)//n + 1):
            if gcd(u, v) == 1 and cobre(n, h, u, v, z):
                yield u, v


def maximais(lista):
    """Uma única cópia de cada intervalo maximal recortado."""
    fim = -1
    for a, b, u, v in sorted(lista, key=lambda i: (i[0], -i[1], i[3], i[2])):
        if b > fim:
            yield a, b, u, v
            fim = b


def custo_residual(n, h, u, v, primos=PRIMOS):
    """check-h12, discriminante inclusive zero, sem trocar pela imagem de unidades."""
    c = 4*n*u*v
    s = origem(n, u, v)
    return sum(all(sinal((s+2*j)**2-c, p) != -1 for p in primos)
               for j in range(h//2+1))
