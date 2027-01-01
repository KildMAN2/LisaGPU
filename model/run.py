"""Assemble once, then drive either or both LISA models."""
import argparse
from pathlib import Path
from assembler import assemble
from lisa import Lisa
from pipeline import Pipeline


def simulate(words, arch, delayed=False, trace=False, preloaded=False, vector=False):
    m = (Lisa if arch == "A" else Pipeline)(words)
    if vector:
        for i, r in enumerate(m.reg):
            m.memory[256+4*i] = 10*(i+1)
            m.memory[512+4*i] = 100*(i+1)
            if preloaded:
                r[5:8] = [256+4*i, 512+4*i, 768+4*i]
    if trace:
        print("core edge PC-before state IF EX WB-valid ready rsp-slot | PC-after state P/A/C x4")
    for e in range(100000):
        ready, response = not delayed or e % 3 == 0, not delayed or e % 4 == 0
        if trace:
            print(arch, e, m.pc, m.state, getattr(m,"fetch_pc","-"), getattr(m,"ex","-"),
                  int(getattr(m,"wb",None) is not None), int(ready), int(response), end=" | ")
        m.step(ready, response)
        if trace:
            print(m.pc, m.state, f"{m.pending:04b}/{m.accepted:04b}/{m.completed:04b}",
                  [r[4] for r in m.reg])
        if m.state == "FAULT":
            raise RuntimeError(f"{arch}: PC {m.pc}: {m.fault}")
        if m.state == "HALTED":
            return e+1, (m.pc, m.reg, m.memory)
    raise TimeoutError("no HALT after 100000 edges")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--arch", choices=["A","B","both"], default="both")
    p.add_argument("--hex", type=Path)
    p.add_argument("--delayed", action="store_true")
    p.add_argument("--trace", action="store_true")
    p.add_argument("--init", choices=["zero","vector","preloaded"])
    a = p.parse_args()
    try:
        words = assemble(a.source)
    except ValueError as exc:
        p.error(str(exc))
    if a.hex:
        if a.hex.resolve() == a.source.resolve():
            p.error("choose a separate HEX output")
        a.hex.write_text("".join(f"{w:08X}\n" for w in words))
    init = a.init or {"vector_add":"vector","vector_preloaded":"preloaded"}.get(a.source.stem,"zero")
    print("Initialization:", init)
    previous = None
    for arch in ("AB" if a.arch == "both" else a.arch):
        cycles, state = simulate(words, arch, a.delayed, a.trace, init=="preloaded", init!="zero")
        pc, regs, mem = state
        print(arch, cycles, "cycles, HALT at", pc, "memory", mem)
        for i, row in enumerate(regs):
            print("lane", i, {f"x{k}": v for k,v in enumerate(row) if v})
        if previous is not None and previous != state:
            raise SystemExit("Architectural state mismatch")
        previous = state
    if a.arch == "both":
        print("MATCH: PC, registers and memory")


if __name__ == "__main__":
    main()
