#!/usr/bin/env python3
"""Verify SHA-256 checksums of all distributed data files in dados/."""
import csv
import hashlib
from pathlib import Path
from modelo import DADOS


def sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def main() -> None:
    manifest = DADOS / "SHA256SUMS.csv"
    seen = set()
    with manifest.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            name = row["file"]
            assert Path(name).name == name and name not in seen, name
            seen.add(name)
            digest = sha((DADOS / name).read_bytes())
            assert digest == row["sha256"], (name, digest, row["sha256"])
    actual = {p.name for p in DADOS.iterdir()
              if p.name not in {"README.md", "SHA256SUMS.csv"}}
    assert seen == actual, (seen ^ actual)
    print(f"SHA-256 OK | {len(seen)} distributed data files verified")


if __name__ == "__main__":
    main()

