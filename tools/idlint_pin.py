"""idlint_pin.py [PATH]: the lint here must be the version pinned in tools/IDLINT_VERSION, whose revisions and anchors
are recorded in rigor tools/revisions/RECORD.md (RIGOR rule 11). A local edit with no record fails.
  python3 tools/idlint_pin.py            # this repo's tools/idlint.py
  python3 tools/idlint_pin.py --plant    # a tampered copy must fail"""
import hashlib, os, shutil, sys, tempfile
def check(path):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
    return h == open("tools/IDLINT_VERSION").read().split()[0], h
if "--plant" in sys.argv:
    d = tempfile.mkdtemp(); p = os.path.join(d, "idlint.py"); shutil.copy("tools/idlint.py", p)
    open(p, "a").write("\n# an edit with no record\n")
    ok, _ = check(p); print(f"idlint pin plant (an unrecorded edit): {'caught' if not ok else 'NOT CAUGHT'}"); sys.exit(0 if not ok else 1)
ok, h = check(sys.argv[1] if len(sys.argv) > 1 else "tools/idlint.py")
print(f"idlint version: {'PINNED' if ok else 'CHANGED WITHOUT A RECORD'} ({h})"); sys.exit(0 if ok else 1)
