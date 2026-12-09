"""The LACE gate. C0: lace/lace.ino, compiled on the desk with a minimal Arduino stub, and the Python port reach the same
state after 777 and 3,000 latches. C2: one lap of the forgetting carry without laying leaves the glass all dark.
--plant: the port with an even stride (4096, the sketch's own TRY); C0 and C2 must both fail."""
import os, shutil, subprocess, sys, tempfile
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lace")
sys.path.insert(0, here)
import lace

def c_state(n):
    d = tempfile.mkdtemp()
    shutil.copy(os.path.join(here, "lace.ino"), os.path.join(d, "lace_desk.cpp"))
    shutil.copy(os.path.join(here, "harness.cpp"), d)
    shutil.copytree(os.path.join(here, "stub"), os.path.join(d, "stub"))
    subprocess.run(["g++", "-O2", "-w", "-Istub", "-o", "harness", "harness.cpp"], cwd=d, check=True)
    return subprocess.run([os.path.join(d, "harness"), str(n)], capture_output=True, text=True, check=True).stdout

def py_state(n):
    L = lace.Lace()
    for _ in range(n):
        L.latch()
    return L.state_text()

def c2():
    L = lace.Lace()
    for _ in range(3600):
        L.latch()
    L.paused = True
    for _ in range(342):
        L.latch()
    return L.popcount()

if __name__ == "__main__":
    plant = "--plant" in sys.argv
    if plant:
        lace.STRIDE = 4096
    same = all(c_state(n) == py_state(n) for n in (777, 3000))
    left = c2()
    ok = same and left == 0
    tag = "planted even stride" if plant else "lace gate"
    print(f"{tag}: port = C after 777 and 3000 latches: {same}; lit dots after a full-lap pause: {left}")
    if plant:
        print(f"lace gate, plant: {'caught' if not ok else 'NOT CAUGHT'}")
        sys.exit(1 if ok else 0)
    sys.exit(0 if ok else 1)
