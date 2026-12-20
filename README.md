# Exceptional Tangents and Minimum-Cost Coverings under Quadratic Filters

Manuscript, verification code, and finite certificate data for the preprint:

> **Exceptional Tangents and Minimum-Cost Coverings under Quadratic Filters**  
> Gabriel Magalhães Nunes Guimarães (ORCID: [0000-0001-6289-2233](https://orcid.org/0000-0001-6289-2233))

Published on Zenodo: [10.5281/zenodo.25437695](https://doi.org/10.5281/zenodo.25437695) ([record](https://zenodo.org/records/25437695)); all versions: [10.5281/zenodo.25437694](https://doi.org/10.5281/zenodo.25437694).

## Contents

- `manuscrito/`: English LaTeX source (`main.tex`, `figuras/escolhas.tex`, `referencias.bib`, `main.bbl`) and compiled manuscript (`main.pdf`, 18 pages).
- `codigo/`: Python 3.10+ standard-library verification scripts (`reproduzir.py` and 12 verifiers); see [codigo/README.md](codigo/README.md).
- `dados/`: 37 data and certificate files plus `SHA256SUMS.csv`; see [dados/README.md](dados/README.md).
- `saidas/`: archived reference outputs for all 12 verification scripts.
- `MANIFESTO.sha256`: SHA-256 checksums for every file in this repository.

## Reproduce the verifications

Requires Python 3.10 or later (standard library only; no external packages, no network access, no AI services). Run without `-O`:

```sh
python3 -B codigo/reproduzir.py            # 7 core checks (fast)
python3 -B codigo/reproduzir.py --completa # all 12 checks (includes full N_56 enumerations)
```

Expected output: every script reports `OK | <script>.py`, matching its archived reference output byte for byte.

Finite checks illustrate and stress-test the statements; they do not substitute for checking the proofs.

## Compile the manuscript

```sh
cd manuscrito
pdflatex -no-shell-escape main.tex   # run three times in total; main.bbl is included
```

## Integrity

```sh
sha256sum -c MANIFESTO.sha256
```

## Companion paper

This preprint builds on the vertex geometry and moving-origin conventions of:

- Gabriel Magalhães Nunes Guimarães, *Integer Coverings of the Hyperbola with Fixed and Moving Origins*, Zenodo preprint, 2026 ([DOI 10.5281/zenodo.25437004](https://doi.org/10.5281/zenodo.25437004); code and data: [hyperbola-integer-coverings](https://github.com/gabrielguimaraessani/hyperbola-integer-coverings)).

## Resources

Preparation, writing, and verification scripts were assisted by AI. Reproduction requires neither AI nor network access. Independent human mathematical review is still pending.

## License

Licensed under [Creative Commons Attribution 4.0 International (CC-BY-4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE).

