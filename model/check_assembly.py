"""Regression checks for source assembly, expected results and stalls."""
import re
from assembler import ROOT, EXAMPLES, assemble, encode
from run import simulate

docs = (ROOT.parent / "docs/INSTRUCTION_EXAMPLES.md").read_text().split("\n## ")
for n, name in enumerate(EXAMPLES, 1):
    expected = [int(w,16) for w in re.findall(r'\x60(0x[\da-fA-F]{8})\x60 *\|', docs[n])]
    assert expected and assemble(ROOT / (name+".asm")) == expected, name

for bad in ("ADD x32,x0,x1", "STORE x1,2048(x2)", "TID", "HALT x1",
            "LOAD x2,-2049(x0)", "BNE x0,x1,4", "MOV x1,x2,x3"):
    try:
        encode(bad)
    except ValueError:
        continue
    raise AssertionError(bad)

assert encode("ADDI x1,x0,-2048") == 0x80000093
assert encode("STORE x2,-4(x1)") == 0xfe20ae23
assert encode("NOP") == 19 and encode("MOV x2,x1") == 0x8133
for name in (*EXAMPLES, "arithmetic", "logic"):
    words = assemble(ROOT / (name+".asm"))
    for delay in (False, True):
        runs = [simulate(words, arch, delay, preloaded=name=="vector_preloaded",
                         vector=name.startswith("vector")) for arch in "AB"]
        assert runs[0][1] == runs[1][1]
        pc, regs, mem = runs[0][1]
        assert pc == 4*(len(words)-1)
        for i, r in enumerate(regs):
            assert r[0] == 0
            if name.startswith("vector"):
                assert mem[768+4*i] == 110*(i+1)
            elif name == "memory_barrier":
                assert r[4] == mem[64+4*i] == i
            elif name == "thread_id":
                assert r[1:4] == [i,2*i,4*i]
            elif name == "arithmetic":
                assert r[3:5] == [7,13]
            else:
                assert r[3:6] == [2,15,13]
        print(name, "delayed" if delay else "normal", runs[0][0], runs[1][0])
