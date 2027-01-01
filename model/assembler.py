"""Assembly for the implemented LISA subset. No external dependencies."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "programs"
EXAMPLES = ("thread_id", "vector_preloaded", "vector_add", "memory_barrier")
R = {"ADD": 0, "SUB": 0, "AND": 7, "OR": 6, "XOR": 4}


def reg(s):
    if not re.fullmatch(r"x(?:[0-9]|[12][0-9]|3[01])", s.lower()):
        raise ValueError(f"expected x0..x31, got {s}")
    return int(s[1:])


def imm(s):
    n = int(s, 0)
    if not -2048 <= n <= 2047:
        raise ValueError("signed immediate outside -2048..2047")
    return n & 4095


def encode(line):
    op, *tail = line.split(maxsplit=1)
    op = op.upper()
    args = [x.strip() for x in tail[0].split(",")] if tail else []
    if not args and op in ("BAR", "HALT", "NOP"):
        return {"BAR": 0x100b, "HALT": 0x2b, "NOP": 0x13}[op]
    if op == "TID":
        d, = args
        return reg(d) << 7 | 11
    if op == "MOV":
        d, a = args
        return encode(f"ADD {d},{a},x0")
    if op in R or op == "ADDI":
        d, a, b = args
        base = reg(d) << 7 | reg(a) << 15
        if op == "ADDI":
            return base | imm(b) << 20 | 19
        return base | reg(b) << 20 | R[op] << 12 | (op == "SUB") << 30 | 51
    if op in ("LOAD", "STORE"):
        r, addr = args
        m = re.fullmatch(r"([^\s()]+)\s*\(\s*(\w+)\s*\)", addr)
        if not m:
            raise ValueError("expected offset(xN)")
        offset = imm(m[1])
        base = reg(m[2]) << 15 | 2 << 12
        if op == "LOAD":
            return base | offset << 20 | reg(r) << 7 | 3
        return base | (offset >> 5) << 25 | reg(r) << 20 | (offset & 31) << 7 | 35
    raise ValueError(f"unsupported instruction or extra operands: {op}")


def assemble(path):
    words = []
    for number, raw in enumerate(Path(path).read_text().splitlines(), 1):
        line = re.split(r"#|;|//", raw)[0].strip()
        if line:
            try:
                words.append(encode(line))
            except ValueError as exc:
                raise ValueError(f"{path}:{number}: {exc}") from exc
    if not words:
        raise ValueError(f"{path}: empty program")
    return words


def example(n):
    return assemble(ROOT / (EXAMPLES[n-1] + ".asm"))
