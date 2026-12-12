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
python3 tools/idlint.py
python3 tools/idlint.py --plant
python3 tools/idlint_pin.py
python3 tools/idlint_pin.py --plant
python3 tools/shlint.py
python3 tools/shlint.py --plant
python3 witness/game.py --check
printf 'The sweep is known else''where as backpropagation.\n' > /tmp/_id_plant.md
if python3 tools/idlint.py /tmp/_id_plant.md > /dev/null; then echo "idlint: PLANT MISSED"; exit 1; else echo "idlint: planted file caught"; fi
