#!/usr/bin/env python3
"""Conferência independente das tabelas históricas. Não mede novos tempos."""
from collections import defaultdict
from decimal import Decimal
from statistics import median
from modelo import N56, aceita, cobre, numeros, tabela
from math import gcd, isqrt


def indexar(nome):
    dados = {}
    for d in tabela(nome):
        chave = numeros(d, "N h T W")
        assert chave not in dados
        dados[chave] = d
    return dados


def reparo():
    antes, depois = indexar("grade.csv.gz"), indexar("reparada.csv.gz")
    assert antes.keys() == depois.keys() and len(antes) == 1296
    assert len({k[0] for k in antes}) == 160
    erros = 0
    for chave, d in antes.items():
        otimo, local = numeros(d, "otimo local")
        assert local >= otimo and int(d["excesso"]) == local-otimo
        erros += local > otimo
        assert (otimo, otimo) == numeros(depois[chave], "otimo excecoes")
    assert erros == 33
    assert sum(int(d["reparos"]) for d in depois.values()) == 12931
    assert sum(int(d["testes"]) for d in depois.values()) == 46347
    novas = indexar("novas.csv")
    assert len(novas) == 48 and all(d["otimo"] == d["excecoes"] for d in novas.values())
    assert numeros(indexar("dirigida.csv")[13498327551799, 64, 14000, 35],
                   "blocos local otimo") == (543, 1, 0)
    assert numeros(indexar("coroa_grade.csv")[254521463409977, 8, 3361, 5],
                   "blocos_coroa excecoes_coroa minimo") == (3806, 22, 21)
    print("check-h5/check-h6 | grade histórica | 33 falhas em 1296, 1296 percursos reparados com E ótimo, "
          "48 controles adicionais")
    print("check-h6 | totais arquivados | 12931 ativações e 46347 testes explícitos")
    casos = {}
    todas = list(tabela("primeiros.csv.gz"))
    for row in todas:
        if int(row["perdida"]):
            n, t, u, v = numeros(row, "N T u v")
            assert u > 0 and 1 <= v <= t and gcd(u, v) == 1
            assert aceita(n, u, v, 35) and cobre(n, 64, u, v, isqrt(n))
            casos[n, t] = int(row["testes"])
    ablacao = list(tabela("ablacao.csv.gz"))
    assert len(todas) == 9240 and len(casos) == len(ablacao) == 3689
    assert {numeros(d, "N T"): int(d["com_fase"]) for d in ablacao} == casos
    assert sum(casos.values()) == 41613 and sum(int(d["sem_fase"]) for d in ablacao) == 189936
    print("check-h6 | ref-214 | 3689 substitutos válidos nos primeiros passos, "
          "41613/189936 testes com/sem poda na tabela")


def paineis():
    for nome, meta in [("painel.csv.gz", (321, 67, 303)), ("adicional.csv.gz", (1397, 872, 1366))]:
        linhas = list(tabela(nome))
        hits = [0, 0]
        for d in linhas:
            p, f, c, g = numeros(d, "B_prioridade B_fixadas B_camadas B_global")
            assert p >= f >= g and c == g
            hits[0] += p == g
            hits[1] += f == g
        assert (len(linhas), *hits) == meta
        print(f"check-h7 | {nome} | registros={len(linhas)} | acertos de P e fixação={hits}, "
              "acordo integral entre camadas e global")


def tempos():
    geometria, algebra = defaultdict(dict), defaultdict(dict)
    fases = defaultdict(list)
    partes = ("preparo_ms", "pontos_ms", "polinomios_ms", "avaliacao_ms", "mdc_ms", "excecoes_ms")
    for d in tabela("tempo_geometria.csv"):
        w, i = numeros(d, "W repeticao")
        assert i not in geometria[w]
        geometria[w][i] = Decimal(d["cpu_ms"])
    for d in tabela("tempos.csv.gz"):
        chave = d["modo"], d["avaliador"], int(d["lote_mdc"])
        i = int(d["repeticao"])
        p, q = numeros(d, "p q")
        assert p*q == N56 and i not in algebra[chave]
        algebra[chave][i] = Decimal(d["total_ms"])
        if chave in (("denso1", "arvore", 64), ("mascaras_exatas", "arvore", 64)):
            for parte in partes:
                fases[chave[0], parte].append(Decimal(d[parte]))
    for w, texto in ((1, "81.43"), (5, "134.99"), (35, "366.08")):
        valores = geometria[w]
        assert set(valores) == set(range(11)) and median(valores.values()) == Decimal(texto)
        print(f"check-m11 | seleção W={w} | 11 registros | mediana={texto} ms")
    for modo, avaliador, lote, meta in (
        ("denso1", "arvore", 64, "1.483"), ("mascaras_exatas", "arvore", 64, "1.127"),
        ("compartilhado", "arvore", 64, "2.729"), ("seis_fases", "arvore", 64, "1.729"),
        ("denso1", "arvore", 1, "1.871"), ("mascaras_exatas", "arvore", 1, "1.981"),
        ("denso1", "horner", 64, "0.727"), ("mascaras_exatas", "horner", 64, "0.701")):
        valores = algebra[modo, avaliador, lote]
        assert set(valores) == set(range(51))
        mediana = median(valores.values()).quantize(Decimal("0.001"))
        assert mediana == Decimal(meta)
        print(f"check-m11 | {modo}, {avaliador}, lote={lote} | 51 registros | mediana={mediana} ms")
    for parte in partes:
        par = tuple(str(median(fases[modo, parte])) for modo in ("denso1", "mascaras_exatas"))
        print(f"check-m11 | lote 64, {parte} | livre={par[0]}, máscaras exatas={par[1]}")
    livre = algebra["denso1", "arvore", 64]
    grupos = algebra["mascaras_exatas", "arvore", 64]
    razao = median(grupos[i]/livre[i] for i in livre)
    assert razao.quantize(Decimal("0.001")) == Decimal("0.754")
    print("check-m11 | mediana das razões pareadas=0,754 | sem cronometragem nova")


if __name__ == "__main__":
    reparo()
    paineis()
    tempos()
