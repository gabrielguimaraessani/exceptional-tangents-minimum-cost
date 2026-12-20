#!/usr/bin/env python3
"""check-h3, check-h10 e check-h12. Enumeração do vértice e programação por prefixos em N56."""
from bisect import bisect_left
from collections import Counter, defaultdict
from functools import cache
from heapq import heappop, heappush
from modelo import (N56 as N, T56 as T, H56 as H, PRIMOS, limites, candidatos,
                    origem, sinal, tabela, numeros, maximais)

INICIO, FIM = limites(N)
# Os quatro primeiros bits representam os quatro primos, na ordem de PRIMOS.
FILTROS = (5, 35, 385, 5005, 1001, 715, 455)
BITS = {w: sum(1 << i for i, p in enumerate(PRIMOS) if w % p == 0) for w in FILTROS}


@cache
def falhas(c):
    return sum(1 << i for i, p in enumerate(PRIMOS) if sinal(c, p) != -1)


@cache
def camadas(p, c, s):
    # Um bit por índice de paridade. O bit é 1 para quadrados, inclusive zero.
    return sum(1 << j for j in range(H//2 + 1)
               if sinal((s+2*j)**2-4*c, p) != -1)


def carga(c, s):
    mascara = (1 << (H//2 + 1)) - 1
    for p in PRIMOS:
        mascara &= camadas(p, c % p, s % p)
    return mascara.bit_count()


class Catalogo:
    """Retém só recordes de fim, respeitando os custos de cada objetivo."""

    def __init__(self):
        self.livre = []
        self.adm = {w: [] for w in FILTROS}
        self.por_carga = []
        self.por_falhas = []
        self.fins_c = defaultdict(lambda: -1)
        self.fins_s = defaultdict(lambda: -1)
        self.privados = {}
        self.maior = self.segundo = self.anterior = INICIO - 1
        self.dono = None

    def trecho_antes(self, proximo):
        # Entre inícios consecutivos, só o maior fim pode abrigar pontos
        # privados. Fins iguais, mesmo de tangentes diferentes, contam duas vezes.
        a = max(self.anterior, self.segundo+1)
        b = min(proximo-1, self.maior)
        if a <= b:
            primeiro, quantidade = self.privados.get(self.dono, (a, 0))
            self.privados[self.dono] = primeiro, quantidade+b-a+1
        self.anterior = proximo

    def incluir(self, a, b, u, v):
        if a != self.anterior:
            self.trecho_antes(a)
        if b > self.maior:
            self.segundo, self.maior = self.maior, b
            self.dono = (u, v)
            self.livre.append((a, b, u, v))
        elif b > self.segundo:
            self.segundo = b

        c = (N*u*v) % 5005
        mascara = falhas(c)
        for w, lista in self.adm.items():
            if not (mascara & BITS[w]) and (not lista or b > lista[-1][1]):
                lista.append((a, b, u, v))
        e, s = int(bool(mascara)), int(mascara.bit_count() >= 2)
        if b > self.fins_s[e, s]:
            self.fins_s[e, s] = b
            self.por_falhas.append((a, b, e, s))
        r = carga(c, origem(N, u, v))
        # Um bloco anterior de mesma classe e carga menor ou igual pode
        # substituir este em todo objetivo linear com pesos não negativos.
        if b > self.fins_c[e, r]:
            self.por_carga.append((a, b, e, r))
            for maior in range(r, H//2+2):
                if self.fins_c[e, maior] >= b:
                    break
                self.fins_c[e, maior] = b


def enumerar():
    # A ordenação por -b faz aparecer o superintervalo antes dos contidos.
    familia = sorted((a, -b, u, v) for a, b, u, v in candidatos(N, H, T, INICIO, FIM))
    catalogo = Catalogo()
    for a, menos_b, u, v in familia:
        catalogo.incluir(a, -menos_b, u, v)
    catalogo.trecho_antes(FIM+1)
    assert len(familia) == 3094275
    print(f"check-h3 | N={N} h={H} T={T} | [{INICIO},{FIM}] | {len(familia)} intervalos")
    return catalogo


def conferir_privadas(cat):
    esperados = {}
    for linha in tabela("privadas.csv"):
        if int(linha["N"]) != N:
            continue
        u, v, a, m, f5, f35 = numeros(linha, "u v primeiro_inteiro_privado "
                                     "numero_inteiros_privados minima_W5 minima_W35")
        bits = falhas((N*u*v) % 5005)
        assert (f5, f35) == (not bits & BITS[5], not bits & BITS[35])
        esperados[u, v] = a, m
    assert cat.privados == esperados
    assert len(esperados) == 50 and max(v for _, v in esperados) == 21
    for w, total in ((5, 33), (35, 43)):
        obrigatorias = {(u, v) for u, v in esperados if falhas(N*u*v % 5005) & BITS[w]}
        assert len(obrigatorias) == total
        escolhidas = {numeros(row, "u v") for row in tabela("excecoes.csv")
                      if numeros(row, "N W") == (N, w)}
        extras = {(12, 23), (13, 19), (13, 18)} if w == 35 else set()
        assert escolhidas == obrigatorias | extras and extras.isdisjoint(esperados)
        permitidas = cat.adm[w] + [(*recorte(u, v), u, v) for u, v in escolhidas]
        assert not list(lacunas(maximais(permitidas)))
        print(f"check-h3 | W={w} | privadas=50, excepcionais privadas={total}, "
              f"adicionais no certificado={sorted(extras)}")


def recorte(u, v):
    from modelo import extremos
    a, b = extremos(N, H, u, v)
    return max(INICIO, a), min(FIM, b)


def lacunas(lista):
    x = INICIO
    for a, b, _, _ in lista:
        if x < a:
            yield x, a-1
        x = max(x, b+1)
    if x <= FIM:
        yield x, FIM


def ambiguos(livre, adm):
    """Particiona a reta nos eventos dos maximais e da união admissível."""
    eventos = Counter()
    for a, b, _, _ in livre:
        eventos[a] += 1
        eventos[b+1] -= 1
    buracos = list(lacunas(adm))
    fronteiras = {x for a, b in buracos for x in (a, b+1)}
    sem, ativos, anterior = False, 0, INICIO
    partes = []
    for x in sorted(eventos.keys() | fronteiras):
        if sem and ativos >= 2 and x > anterior:
            if partes and partes[-1][1]+1 == anterior and partes[-1][2] == ativos:
                partes[-1] = (partes[-1][0], x-1, ativos)
            else:
                partes.append((anterior, x-1, ativos))
        if x in fronteiras:
            sem = not sem
        ativos += eventos[x]
        anterior = x
    return sum(b-a+1 for a, b in buracos), partes


def caminhada(livre, adm):
    """P e a reotimização das exceções fixadas, com intervalos já maximais."""
    def busca(lista):
        fins = [i[1] for i in lista]

        def primeiro(z):
            j = bisect_left(fins, z)
            if j < len(lista) and lista[j][0] <= z:
                return lista[j]
            return None
        return primeiro

    qualquer, aprovada = busca(livre), busca(adm)
    z, blocos, escolhidas = FIM, 0, []
    while z >= INICIO:
        item = aprovada(z)
        if item is None:
            item = qualquer(z)
            assert item
            escolhidas.append(item)
        blocos += 1
        z = item[0]-1
    fixas = busca(list(maximais(adm + escolhidas)))
    z, total = FIM, 0
    while z >= INICIO:
        a, b, u, v = fixas(z)
        assert a <= z <= b and recorte(u, v) == (a, b)
        z = a-1
        total += 1
    return len(escolhidas), blocos, total


def dp(lista, peso_b, peso_c):
    """Fórmula (13). Desempata o peso por B e depois pelo custo residual."""
    heap = [((0, 0, 0, 0), 1-INICIO)]

    def prefixo(x):
        while heap and -heap[0][1] < x:
            heappop(heap)
        assert heap, ("prefixo inviável", x)
        return heap[0][0]

    for a, b, e, r in lista:
        exc, soma, blocos, residuo = prefixo(a-1)
        proposta = (exc+e, soma+peso_b+peso_c*r, blocos+1, residuo+r)
        heappush(heap, (proposta, -b))
    exc, soma, blocos, residuo = prefixo(FIM)
    assert soma == peso_b*blocos+peso_c*residuo
    return exc, blocos, residuo


def conferir_dominio(cat):
    linhas = {int(d["W"]): d for d in tabela("dominio.csv.gz")
              if numeros(d, "N h T") == (N, H, T)}
    esperados = {int(d["W"]): numeros(d, "excecoes_minimas minimo_de_blocos_condicionado")
                 for d in tabela("otimo.csv")}
    for w in (1, *FILTROS):
        adm = cat.livre if w == 1 else cat.adm[w]
        total, trechos = ambiguos(cat.livre, adm)
        qtd = sum(b-a+1 for a, b, _ in trechos)
        if w in (455, 715, 1001, 385):
            # Retirado um primo de 5005, a multiplicidade geométrica é a
            # mesma. Zero ambiguidades implica restauração em cada posição.
            assert qtd == 0
        if w not in linhas and w != 1:
            continue
        if w == 5005:
            cert = sorted(numeros(d, "lo hi maximais") for d in tabela("trechos.csv"))
            assert trechos == cert and qtd == 308430
        # Permitir pagar uma exceção por uma admissível é redundante.
        registros = [(a, b, 0, 0) for a, b, _, _ in adm]
        registros.extend((a, b, 1, 0) for a, b, _, _ in cat.livre)
        e, blocos, _ = dp(sorted(registros), 1, 0)
        marcas, prioridade, fixadas = caminhada(cat.livre, adm)
        assert marcas == e
        if w in esperados:
            assert (e, blocos) == esperados[w]
        if w in linhas:
            assert (total, qtd, e, blocos, fixadas) == numeros(
                linhas[w], "sem_admissivel ambiguos E_global B_global B_fixadas")
        if w == 35:
            assert prioridade == 8065
            print(f"check-h8 | W=35 | maior alcance nas duas classes, B_P={prioridade}")
        print(f"check-h3/check-h10 | W={w} | E*={e} B*={blocos} fixadas={fixadas} "
              f"sem admissível={total} ambíguos={qtd}")
    print("check-h10 | Remover qualquer primo de 5005 restaura cobertura em todos os ambíguos.")


def fronteira(lista, nome, pares):
    """Certifica extremos e cada reta de suporte. Não interpola soluções."""
    primeiro = dp(lista, 1, 0)
    ultimo = dp(lista, 0, 1)
    assert primeiro == (456, *pares[0]) and ultimo == (456, *pares[-1])
    anterior = None
    for (b, c), (d, f) in zip(pares, pares[1:]):
        a, k = c-f, d-b
        assert a > 0 and k > 0
        if anterior:
            assert anterior[0]*k > a*anterior[1], "inclinações fora de ordem"
        anterior = a, k
        # No empate, menor B seleciona o extremo esquerdo do segmento.
        assert dp(lista, a, k) == (456, b, c), (nome, b, c)
    print(f"check-h12 | {nome} | extremos e retas de suporte de {len(pares)} pares confirmados")


def main():
    cat = enumerar()
    conferir_privadas(cat)
    conferir_dominio(cat)
    camadas = [numeros(d, "B camadas") for d in tabela("fronteira.csv")
               if numeros(d, "N h T E") == (N, H, T, 456)]
    assert len(camadas) == 44
    for a, b, esperado in [(1, 0, (12321, 12124)), (19, 10, (12804, 10755)),
                           (0, 1, (14243, 9593))]:
        resultado = dp(cat.por_carga, a, b)
        assert resultado == (456, *esperado)
        print(f"check-h12 | pesos ({a},{b}) | (E,B,C)={resultado}")
    fronteira(cat.por_carga, "camadas", camadas)
    outros = [numeros(d, "B S") for d in tabela("envelope.csv") if int(d["E"]) == 456]
    assert outros[0] == (12321, 312) and outros[-1] == (13120, 65)
    fronteira(cat.por_falhas, "falhas em dois ou mais primos", outros)
    print("check-h12 | (B,S) =", outros[0], "e", outros[-1], "para E=456")


if __name__ == "__main__":
    main()
