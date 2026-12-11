#!/usr/bin/env python3
"""shlint.py [SCRIPT ...]: find checks in a `set -e` shell gate whose failure the script cannot see (RIGOR rule 3).

Under `set -e` the shell does not stop for a command that is negated (`! cmd`), for any command in an `a && b` or
`a || b` list except the last, or for any stage of a pipeline except the last (POSIX sh has no pipefail). A check in
one of those places can fail and the gate still prints green. Flagged, at statement level:
  S1  a negated command                     ! grep -q Overfull main.log
  S2  an && list                            cmp a b && echo "same"
  S3  a failure discarded                   cmd || true
  S4  a pipe whose earlier stages' status is discarded
A line that ends with `# status: <what reads its result>` is passed: the exemption carries its reason (rule 11).
Safe and passed: conditions of if/elif/while/until, function definitions, `( a && b )` as a whole statement (the
subshell's status is the failing command's), and `cmd || exit 1`.
  python3 tools/shlint.py               # every *.sh in the repo that sets -e
  python3 tools/shlint.py --plant       # planted unsafe lines must be flagged, safe lines must pass
"""
import os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANTS = ["! grep -q Overfull main.log", "cmp a b && echo same", "python3 tools/ledger.py verify || true",
          "(cd forge && python3 tests/run.py | grep -q PASSED) && echo passed",
          "lake env lean Audit.lean 2>&1 | grep -o AUDIT > audit.txt"]
SAFE = ["if cmp -s a b; then echo same; else exit 1; fi", "python3 tools/check.py || exit 1",
        "(cd auditor && lake build > /dev/null && python3 gate.py)", "layout_ok() { ! grep -q Overfull \"$1\"; }",
        "python3 tools/check.py | tee gate.txt   # status: the next line greps gate.txt for the verdict",
        "printf 'x\\n' > /tmp/plant.md", "cmp a b",
        "[ \"$r1\" = \"$r2\" ] && echo same || echo different   # status: printed for the reader; not gated"]


def strip(line):
    line = re.sub(r"'[^']*'|\"(?:[^\"\\\\]|\\\\.)*\"", "''", line)        # quoted text says nothing about status
    line = re.sub(r"\$\([^)]*\)", "''", line)                           # nor does a command substitution's inside
    return line


def flags(line):
    s = line.strip()
    if not s or s.startswith("#") or re.match(r"(if|elif|while|until|then|else|fi|do|done|esac|case)\b", s):
        return []
    if re.match(r"[\w.-]+\s*\(\)\s*\{", s):
        return []
    if re.search(r"#\s*status:\s*\S", s):
        return []
    code = strip(s.split(" #")[0] if " #" in s else s)
    if code.startswith("(") and code.rstrip(" ;").endswith(")"):
        return []                                                        # a whole subshell is one statement
    out = []
    if re.match(r"!\s", code): out.append("S1 negated command")
    depth = 0; top = ""
    for ch in code:                                                       # what sits outside parentheses
        if ch == "(": depth += 1
        elif ch == ")": depth -= 1
        elif depth == 0: top += ch
    if "&&" in top: out.append("S2 && list")
    if re.search(r"\|\|\s*(true|:)\s*$", top): out.append("S3 failure discarded")
    if re.search(r"(?<!\|)\|(?!\|)", top): out.append("S4 pipe discards earlier status")
    return out


def scripts():
    for dp, dns, fs in os.walk(REPO):
        dns[:] = [d for d in dns if d not in (".git", ".lake", "node_modules", "__pycache__", "build")]
        for f in fs:
            if f.endswith(".sh"):
                p = os.path.join(dp, f)
                if re.search(r"^\s*set -e", open(p, encoding="utf-8", errors="replace").read(), re.M):
                    yield p


if __name__ == "__main__":
    if "--plant" in sys.argv:
        missed = [p for p in PLANTS if not flags(p)]; wrong = [s for s in SAFE if flags(s)]
        print(f"shlint plants: {len(PLANTS) - len(missed)} of {len(PLANTS)} flagged; safe lines: {len(SAFE) - len(wrong)} of {len(SAFE)} pass"
              + (f"; MISSED {missed}" if missed else "") + (f"; WRONGLY FLAGGED {wrong}" if wrong else ""))
        sys.exit(1 if missed or wrong else 0)
    total = n = 0
    for p in [os.path.abspath(a) for a in sys.argv[1:]] or sorted(scripts()):
        n += 1
        for i, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
            for f in flags(line):
                print(f"{os.path.relpath(p, REPO)}:{i}: {f}: {line.strip()[:110]}"); total += 1
    print(f"shlint: {'PASS' if not total else 'FAIL'} ({total} flags in {n} scripts that set -e)")
    sys.exit(1 if total else 0)
