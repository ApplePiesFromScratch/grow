"""The Lean gate: lean/Grow.lean must compile with no errors, and every #print axioms line must say the theorem depends
on no axioms. --plant replaces one proof with sorry; the gate must then fail."""
import re, subprocess, sys, tempfile, os, shutil

EXPECTED = 12

def gate(path):
    r = subprocess.run(["lean", path], capture_output=True, text=True, cwd=os.path.dirname(path))
    out = r.stdout + r.stderr
    clean = len(re.findall(r"does not depend on any axioms", out))
    dirty = re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", out)
    errors = len(re.findall(r": error", out))
    ok = r.returncode == 0 and errors == 0 and not dirty and clean == EXPECTED
    return ok, f"{clean} of {EXPECTED} theorems with no axioms; {len(dirty)} with axioms {dirty[:2]}; {errors} errors"

if __name__ == "__main__":
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lean", "Grow.lean")
    if "--plant" in sys.argv:
        d = tempfile.mkdtemp()
        shutil.copy(os.path.join(os.path.dirname(src), "lean-toolchain"), d)
        text = open(src).read()
        planted = text.replace("theorem books_shut (es : List Ev) : (runBook ⟨0, 0, 0⟩ es).shut := run_shut es _ rfl",
                               "theorem books_shut (es : List Ev) : (runBook ⟨0, 0, 0⟩ es).shut := sorry")
        assert planted != text
        open(os.path.join(d, "Grow.lean"), "w").write(planted)
        ok, why = gate(os.path.join(d, "Grow.lean"))
        print(f"lean gate, planted sorry in books_shut: {'NOT CAUGHT' if ok else 'caught'} ({why})")
        sys.exit(1 if ok else 0)
    ok, why = gate(os.path.abspath(src))
    print(f"lean gate: {'PASS' if ok else 'FAIL'} ({why})")
    sys.exit(0 if ok else 1)
