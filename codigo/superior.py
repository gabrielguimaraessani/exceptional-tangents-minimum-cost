#!/usr/bin/env python3
"""check-m10. Recalcula a tabela superior de ref-204 sem ler escolhas do seletor."""
from array import array
from math import gcd, isqrt, prod
from modelo import (candidatos, origem, tabela, numeros, raiz_acima, margem)
from moveis import imagem

ALTURA = 64
MODULOS = (16, 3, 5, 7, 11)


def estatisticas(n, pares):
    """Conta camadas e classes no discriminante e na imagem de unidades."""
    ruins = 0
    vivos = [0, 0]
    classes = [0, 0]
    uniao = set()
    quadrados = {m: {j*j % m for j in range(m)} for m in MODULOS}
    for u, v in pares:
        limpa = gcd(u*v, 30) == 1
        ruins += not limpa
        s = origem(n, u, v)
        disc, exata = {}, {}
        for m in MODULOS:
            disc[m] = {x for x in range(m) if (x*x-4*n*u*v) % m in quadrados[m]
                       and (m != 16 or (x-u-v) % 2 == 0)}
            exata[m] = imagem(m, n*u % m, v % m)
            assert exata[m] <= disc[m]
        for i, mapa in enumerate((disc, exata)):
            classes[i] += prod(len(mapa[m]) for m in MODULOS)
            indices = {j for j in range(ALTURA//2+1) if
                       all((s+2*j) % m in mapa[m] for m in MODULOS)}
            vivos[i] += len(indices)
            if i and limpa:
                uniao.update(indices)
    return len(pares), ruins, *vivos, *classes, len(uniao)


def calcular(n):
    lo, hi = raiz_acima(n), isqrt(2*n)
    tamanho = hi-lo+1
    # Como delta=64, o teto é o menor inteiro cuja quarta potência alcança 2N.
    t = raiz_acima(raiz_acima(2*n))
    assert (t-1)**4 < 2*n <= t**4 and gcd(n, prod(MODULOS)) == 1
    # Codificação explícita em vetores compactos. A maior chave escolhe
    # maior fim e, em empate, menor (v,u). O valor zero denota ausência.
    base_u = (t*hi**2 + margem(t, ALTURA, hi))//n+1
    base_par = (t+1)*base_u
    assert (tamanho+1)*base_par < 2**64 and base_par < 2**32

    def par(codigo):
        v, u = divmod(codigo, base_u)
        return u, v

    livres = array("Q", [0])*tamanho
    limpas = array("Q", [0])*tamanho
    mudanca = array("i", [0])*(tamanho+1)
    identidade = array("I", [0])*(tamanho+1)
    total = 0
    for a, b, u, v in candidatos(n, ALTURA, t, lo, hi):
        total += 1
        i, j = a-lo, b-lo+1
        codigo = v*base_u + u
        chave = j*base_par + base_par-1-codigo
        if chave > livres[i]:
            livres[i] = chave
        if gcd(u*v, 30) == 1 and chave > limpas[i]:
            limpas[i] = chave
        # Cada par entra e sai uma vez. O XOR recupera o dono se há um só.
        mudanca[i] += 1
        mudanca[j] -= 1
        identidade[i] ^= codigo
        identidade[j] ^= codigo

    privadas = set()
    ativas = dono = alcance = fim_limpo = fim_excecao = 0
    excecoes = []
    for i in range(tamanho):
        ativas += mudanca[i]
        dono ^= identidade[i]
        assert ativas > 0
        if ativas == 1:
            u, v = par(dono)
            if gcd(u*v, 30) != 1:
                privadas.add(dono)
        if livres[i]//base_par > alcance:
            alcance, inicio = livres[i]//base_par, i
        fim_limpo = max(fim_limpo, limpas[i]//base_par)
        if i >= fim_limpo and i >= fim_excecao:
            # Entre os empates de alcance da exceção, conserva o início mais antigo.
            assert alcance > i
            excecoes.append(inicio)
            fim_excecao = alcance
    del mudanca, identidade
    for i in excecoes:
        limpas[i] = max(limpas[i], livres[i])

    caminhos = {}
    for nome, vetor in (("livre", livres), ("duas_vias", limpas)):
        pares = []
        proximo = melhor = 0
        for i, chave in enumerate(vetor):
            if chave > melhor:
                melhor = chave
            if i == proximo:
                proximo, resto = divmod(melhor, base_par)
                assert proximo > i
                pares.append(par(base_par-1-resto))
        assert proximo == tamanho
        caminhos[nome] = estatisticas(n, pares)
    assert caminhos["duas_vias"][1] == len(excecoes)
    return (lo, hi, t, total, len(privadas), len(excecoes)), caminhos


def main():
    metas = {}
    for linha in tabela("superior.csv"):
        metas.setdefault(int(linha["N"]), {})[linha["seletor"]] = linha
    for n, modos in metas.items():
        dados, caminhos = calcular(n)
        for nome, d in modos.items():
            assert dados == numeros(d, "inicio fim T candidatos porosas_individuais minimo_porosas")
            assert caminhos[nome] == numeros(
                d, "blocos porosas camadas_discriminante camadas_hiperbole "
                   "soma_classes_discriminante soma_classes_hiperbole uniao_indices_r_das_limpas"
            ), (n, nome, caminhos[nome])
        print(f"check-m10 | N={n} T={dados[2]} | tangentes={dados[3]} "
              f"privadas excepcionais={dados[4]} E*={dados[5]}")
        for nome, linha in caminhos.items():
            print(f"  {nome} | B={linha[0]}, camadas na imagem={linha[3]}")


if __name__ == "__main__":
    main()
