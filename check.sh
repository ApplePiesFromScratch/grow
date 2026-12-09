#!/bin/sh
# The gate, the Lean gate (with its planted fault), and the ledger's chain.
set -e
cd "$(dirname "$0")"
python3 check.py
python3 tools/lean_gate.py
python3 tools/lean_gate.py --plant
python3 tools/lace_check.py
python3 tools/lace_check.py --plant
python3 tools/ledger.py verify
python3 tools/wordlint.py README.md
