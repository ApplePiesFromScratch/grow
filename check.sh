#!/bin/sh
# The gate and the ledger's chain.
set -e
cd "$(dirname "$0")"
python3 check.py
python3 tools/ledger.py verify
python3 tools/wordlint.py README.md
