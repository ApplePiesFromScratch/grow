#!/usr/bin/env python3
"""idlint.py [PATH ...]: refuse wording that turns agreeing outputs into one method.

Two methods whose outputs agree on some inputs stay two methods: what each takes as primitive (a state and its
generator, a configuration between boundaries, an adjoined infinitesimal, a reading and its moves) is not carried
by the agreement. Write the agreement, the inputs it holds on, and each side's primitives. Do not write that one is
the other, coincides with it, reduces to it, is known elsewhere as it, or that reaching the same output confirms it.
See rigor docs/CONFLATIONS.md.

A phrase inside `backticks` or "double quotes" is only named, and passes. Fenced code blocks in .md are skipped.
Files and lines listed in tools/idlint_skip.txt are skipped, each with its reason (verbatim sources are not ours).
  python3 tools/idlint.py            # every text file in the repo
  python3 tools/idlint.py --plant    # the planted sentences must all be caught
"""
import os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDENTITY = re.compile(
    r"\b(?:coincides? with|coincide (?:on|exactly|everywhere)|they coincide|primitives? coincide|"
    r"is the same as (?:the|a|an)\b|the same algebra|the algebra is the same|same mathematics|"
    r"(?:known|better known) (?:elsewhere )?as|this is (?:the )?(?:proportional navigation|backprop\w*|dual numbers)|"
    r"(?:is|are) (?:dual numbers|backprop\w*|autograd|automatic differentiation)\b|is dual mix|"
    r"reduces to (?:the|a|an)\b|is equivalent to|are equivalent\b|asserted as equivalent|"
    r"is isomorphic to|is nothing but|"
    r"confirmation(?:,| that the route works,) not (?:a )?discovery|route differs, not the destination|"
    r"same destination|wears its engineering|(?:is|has) the same shape as|"
    r"(?:is|are) (?:exactly |precisely )?the (?:Polyak|Newton|Simpson|Hebbian|Bayes|Kalman|adjoint)\w*(?: step| rule| method| gradient)?\b)",
    re.I)
EXTS = (".md", ".tex", ".txt", ".py", ".lean", ".c", ".h", ".ino", ".cpp")
PLANTS = [
    "The pair arithmetic coincides with dual numbers.",
    "The backward sweep is known elsewhere as reverse-mode differentiation.",
    "Readings in the workbook are dual numbers on Q.",
    "Arriving at Simpson's weight is confirmation, not discovery.",
    "The two primitives coincide while each path ends in its own slot.",
    "Schrödinger's order is equivalent to the path integral.",
    "The anchored step is the Polyak step.",
    "Doubling the push share has the same shape as sound's speed.",
]


def skips():
    p = os.path.join(REPO, "tools", "idlint_skip.txt")
    out = set()
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip() and not l.startswith("#"):
                out.add(l.split("#")[0].strip())
    return out


def flags_in(text, md=False, prose=True):
    out, fence = [], False
    for i, line in enumerate(text.splitlines(), 1):
        if md and line.lstrip().startswith("```"):
            fence = not fence; continue
        if fence:
            continue
        bare = re.sub(r"`[^`]*`", "", line)
        if prose:                                    # in code, a quoted string is a claim the program prints
            bare = re.sub(r"\"[^\"\n]*\"|“[^”]*”", "", bare)
        for m in IDENTITY.finditer(bare):
            out.append((i, m.group(0), line.strip()[:120]))
    return out


def targets():
    for dp, dns, fs in os.walk(REPO):
        dns[:] = [d for d in dns if d not in (".git", ".lake", "node_modules", "__pycache__", "build")]
        for f in fs:
            if f.endswith(EXTS) and f not in ("idlint.py", "idlint_skip.txt"):
                yield os.path.join(dp, f)


if __name__ == "__main__":
    if "--plant" in sys.argv:
        missed = [s for s in PLANTS if not flags_in(s)]
        print(f"idlint plants: {len(PLANTS) - len(missed)} of {len(PLANTS)} caught" + (f"; MISSED {missed}" if missed else ""))
        sys.exit(1 if missed else 0)
    sk = skips(); total = files = 0
    paths = [os.path.abspath(a) for a in sys.argv[1:]] or sorted(targets())
    for t in paths:
        rel = os.path.relpath(t, REPO)
        if rel in sk or any(k.endswith("/") and rel.startswith(k) for k in sk):
            continue
        files += 1
        try:
            text = open(t, encoding="utf-8").read()
        except UnicodeDecodeError:
            continue
        for i, w, l in flags_in(text, t.endswith(".md"), t.endswith((".md", ".tex", ".txt"))):
            if f"{rel}:{i}" in sk:
                continue
            print(f"{rel}:{i}: '{w}' in: {l}"); total += 1
    print(f"idlint: {'PASS' if not total else 'FAIL'} ({total} flags in {files} files)")
    sys.exit(1 if total else 0)
