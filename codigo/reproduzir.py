#!/usr/bin/env python3
"""Executa os verificadores deste suplemento e compara as saídas sem alterá-las."""
import argparse
from difflib import unified_diff
from pathlib import Path
import subprocess
import sys

PASTA = Path(__file__).resolve().parent
SAIDAS = (PASTA.parent if PASTA.name == "codigo" else PASTA) / "saidas"
BASICOS = ("integridade", "pequenos", "ausencias", "coberturas",
           "espacamentos", "mascaras", "registros")
AMPLIADOS = ("coroa", "otimos", "moveis", "superior", "vizinhanca")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--completa", action="store_true",
                   help="inclui enumerações de maior duração e uso de memória")
    args = p.parse_args()
    for nome in BASICOS + (AMPLIADOS if args.completa else ()):
        comando = [sys.executable, "-B", "-E", "-s", "-X", "utf8", str(PASTA / (nome+".py"))]
        atual = subprocess.run(comando, check=True, stdout=subprocess.PIPE,
                               text=True, encoding="utf-8").stdout
        esperado = (SAIDAS / (nome+".txt")).read_text(encoding="utf-8")
        if atual != esperado:
            diferenca = unified_diff(esperado.splitlines(True), atual.splitlines(True),
                                      fromfile="arquivado", tofile="execução")
            raise SystemExit(nome + "\n" + "".join(diferenca))
        print(f"OK | {nome}.py", flush=True)


if __name__ == "__main__":
    main()
