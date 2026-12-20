# Data and certificate files

This directory contains 37 CSV / gzipped-CSV data and certificate files used by the verification scripts in `../codigo/`, together with `SHA256SUMS.csv`.

## Conventions

- All geometric intervals have **inclusive** integer endpoints.
- In `tetos.csv.gz` and `coroa_a.csv.gz`, the `esquerda` column stores the unclipped geometric left endpoint; in optimal-covering lists, endpoints are clipped to the integer domain `D`.
- Fixed-origin blocks use the first height of parity `u + v` at or above `2 * sqrt(N * u * v)`. Moving-origin ranges use the discrete minimum over the given integer interval `[A, B]`.
- In character-signature bitmasks for `W = 5005`, bit 0 corresponds to 5, followed by 7, 11, and 13 (a set bit denotes `+1`).
- In moving-origin walk codes, `0, 1, 2, 3, 4` denote `++, +-, -+, --` and unconstrained, respectively.

## Integrity

Run `python3 -B codigo/integridade.py` from the repository root to verify the SHA-256 digest of every distributed data file.

