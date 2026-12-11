#!/usr/bin/env python3
"""idlint.py [PATH ...]: refuse wording that turns agreeing outputs into one method.

Two methods whose outputs agree on some inputs stay two methods: what each takes as primitive (a state and its
generator, a configuration between boundaries, an adjoined infinitesimal, a reading and its moves) is not carried
by the agreement. Write the agreement, the inputs it holds on, and each side's primitives. Do not write that one is
the other, coincides with it, reduces to it, is known elsewhere as it, or that reaching the same output confirms it.
See rigor docs/RIGOR.md rules 10 and 11 and docs/IDENTITY_VECTOR.md for the variants.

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
    r"(?:is|are) (?:exactly |precisely )?the (?:Polyak|Newton|Simpson|Hebbian|Bayes|Kalman|adjoint)\w*(?: step| rule| method| gradient)?\b|"
    # v2, the variants (IDENTITY_VECTOR.md): subsumption, priority, limit, merged class, persistence, verdict
    r"(?:is|are) (?:just |merely |only )?(?:a |an )?special cases? of|in disguise\b|"
    r"(?:is|are) (?:really|essentially|secretly|fundamentally) (?:a|an|the|just)\b|boils? down to\b|nothing more than\b|"
    r"re-?discover\w*|re-?invent\w*|nothing new\b|"
    r"recovers? (?:the )?(?:full )?(?:classical|standard|textbook|ordinary|usual|calculi)\b|emerges? as (?:the|a|an)\b|continuum limit of\b|"
    r"two sides of (?:the )?same coin|one and the same\b|equivalent (?:formulations?|descriptions?|pictures?|theories)\b|"
    r"is the same (?:thing|object|entity|system|agent|child|person) (?:as|over|across)\b|identical (?:copies|agents|children|units|starts?)\b|"
    r"confirms? (?:the )?(?:standard|known|classical|established)\b|(?:is|are) (?:trivial|redundant) (?:given|because|since)\b|"
    # v3, the agent variant: an abstraction or one of our own tools given intentions (the market decided)
    r"\b(?:rigor|discipline|the gate|the kernel|the framework|the method|the model|the matrix|the procedure|the rules?|"
    r"the lint|the check|the auditor|the calculus|the alphabet|nature|reality|the universe)(?:'s own \w+)? "
    r"(?:demands|wants|knows|believes|insists|pretends|cares|hopes|intends|prefers)\b|refuses to pretend\b)",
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
    # v2 plants, one or more per variant
    "The readings are a special case of dual numbers.",
    "This calculus is dual numbers in disguise.",
    "Arithmetic is really just process.",
    "The two-cut rule rediscovers coupled learning.",
    "At n = 2 the carrier recovers the classical signature.",
    "The state picture and the path picture are two sides of the same coin.",
    "Both children start as identical copies.",
    "The agreement confirms the standard result.",
    # v3 plants: the agent variant
    "Rigor demands that every claim be sealed.",
    "The gate knows which carriers are closed.",
    "The diary's own rigor demands two honesties.",
]
CLEAN = [  # correct statements of agreement and difference: flagging any of these is the mirror error
    "The outputs agree on every closure checked; the primitives differ.",
    "The weights agree; the methods stay two.",
    "Reproduce the failure, then fix it.",
    "You cannot recover the pair from its value alone.",
    "Agreement of outputs is checked on 300 random graphs.",
    "At n = 2 the tables agree with the classical signature.",
    "Schrödinger's order takes a state as primary; the path integral takes relations between boundaries.",
    "Their outputs part at the first shared boundary.",
    "The gate refuses a carrier that is not closed over V.",
    "Running the rule gives latch 21.",
    "It does not make the matrix prefer the relational model.",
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
        wrong = [s for s in CLEAN if flags_in(s)]
        print(f"idlint plants: {len(PLANTS) - len(missed)} of {len(PLANTS)} caught" + (f"; MISSED {missed}" if missed else "")
              + f"; clean sentences: {len(CLEAN) - len(wrong)} of {len(CLEAN)} pass" + (f"; FLAGGED {wrong}" if wrong else ""))
        sys.exit(1 if missed or wrong else 0)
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
