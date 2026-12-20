# Verification scripts

All scripts require Python 3.10+ with the standard library only. Do not pass `-O` or `-OO`. Use `-B` to avoid writing bytecode caches.

## Commands

Run from the repository root:

```sh
python3 -B codigo/reproduzir.py            # 7 core checks
python3 -B codigo/reproduzir.py --completa # all 12 checks
```

## Scripts

| Script | Scope |
|---|---|
| `integridade.py` | Verifies SHA-256 digests of all 37 data files in `dados/` against `dados/SHA256SUMS.csv` |
| `pequenos.py` | Small-instance pointwise incidence, 7-to-5 block separation, and two-point oracle equivalence with/without primitivity |
| `ausencias.py` | Exhaustive negative bounds (e.g., no admissible tangent at `z = 230088496` up to `v <= 871803` for `N_56, W = 35`) |
| `coberturas.py` | Positive covering lists for `T = 50000, 300000, 871804` and witness checks |
| `espacamentos.py` | Exact computation of modular gap parameters `J_35, J_385, J_5005` |
| `mascaras.py` | Exact modular images, prime-power counts, mod-16/15-leaf template, and leaf-distinction pretest |
| `registros.py` | Archived timing medians and heuristic grid summary comparisons |
| `coroa.py` | Local crown heuristic failure cases and verified replacements |
| `otimos.py` | Full `N_56` tangent enumeration (`3,094,275` tangents), private integers, global DP (`E_*, B_*`), and Pareto frontier (`B, C, S`) |
| `moveis.py` | Five moving-origin walks, leftward non-extendability, uniqueness with fixed endpoints, masks, and scalar dispatch |
| `superior.py` | Upper-side coprime-to-30 enumeration (`24,733,741` tangents) and mod-18480 sieve comparison |
| `vizinhanca.py` | Ambiguity panel (`W = 5005`) and counterexample `V > J` at `z = 529929794` |

