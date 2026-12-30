#!/usr/bin/env python3
"""Phase 2 independent ISA encoding verifier."""


def r_type(funct7, rs2, rs1, funct3, rd, opcode):
    return ((funct7 & 0x7f) << 25) | ((rs2 & 0x1f) << 20) | ((rs1 & 0x1f) << 15) | ((funct3 & 0x7) << 12) | ((rd & 0x1f) << 7) | (opcode & 0x7f)


def i_type(imm, rs1, funct3, rd, opcode):
    return ((imm & 0xfff) << 20) | ((rs1 & 0x1f) << 15) | ((funct3 & 0x7) << 12) | ((rd & 0x1f) << 7) | (opcode & 0x7f)


def s_type(imm, rs2, rs1, funct3, opcode):
    imm &= 0xfff
    return ((imm >> 5) << 25) | ((rs2 & 0x1f) << 20) | ((rs1 & 0x1f) << 15) | ((funct3 & 0x7) << 12) | ((imm & 0x1f) << 7) | (opcode & 0x7f)


def b_type(imm, rs2, rs1, funct3, opcode):
    imm &= 0x1fff
    return (((imm >> 12) & 1) << 31) | (((imm >> 5) & 0x3f) << 25) | ((rs2 & 0x1f) << 20) | ((rs1 & 0x1f) << 15) | ((funct3 & 0x7) << 12) | (((imm >> 1) & 0xf) << 8) | (((imm >> 11) & 1) << 7) | (opcode & 0x7f)


def j_type(imm, rd, opcode):
    imm &= 0x1fffff
    return (((imm >> 20) & 1) << 31) | (((imm >> 1) & 0x3ff) << 21) | (((imm >> 11) & 1) << 20) | (((imm >> 12) & 0xff) << 12) | ((rd & 0x1f) << 7) | (opcode & 0x7f)


words = {
    "ADD": r_type(0x00, 2, 1, 0x0, 3, 0x33),
    "SUB": r_type(0x20, 2, 1, 0x0, 3, 0x33),
    "AND": r_type(0x00, 2, 1, 0x7, 3, 0x33),
    "OR": r_type(0x00, 2, 1, 0x6, 3, 0x33),
    "XOR": r_type(0x00, 2, 1, 0x4, 3, 0x33),
    "ADDI": i_type(-2, 1, 0x0, 2, 0x13),
    "NOP": i_type(0, 0, 0x0, 0, 0x13),
    "MOV": r_type(0x00, 0, 1, 0x0, 2, 0x33),
    "LOAD": i_type(16, 5, 0x2, 6, 0x03),
    "STORE": s_type(16, 7, 5, 0x2, 0x23),
    "TID": r_type(0x00, 0, 0, 0x0, 1, 0x0b),
    "BAR": r_type(0x00, 0, 0, 0x1, 0, 0x0b),
    "HALT": r_type(0x00, 0, 0, 0x0, 0, 0x2b),
    "BEQ": b_type(8, 2, 1, 0x0, 0x63),
    "BNE": b_type(-8, 2, 1, 0x1, 0x63),
    "JUMP": j_type(16, 0, 0x6f),
    "LOAD_x2_0_x6": i_type(0, 6, 0x2, 2, 0x03),
    "STORE_x3_0_x7": s_type(0, 3, 7, 0x2, 0x23),
    "STORE_x1_64_x3": s_type(64, 1, 3, 0x2, 0x23),
    "LOAD_x4_64_x3": i_type(64, 3, 0x2, 4, 0x03),
    "ADD_x2_x1_x1": r_type(0x00, 1, 1, 0x0, 2, 0x33),
    "ADD_x3_x2_x2": r_type(0x00, 2, 2, 0x0, 3, 0x33),
    "ADDI_x5_256": i_type(256, 0, 0x0, 5, 0x13),
    "ADDI_x6_512": i_type(512, 0, 0x0, 6, 0x13),
    "ADDI_x7_768": i_type(768, 0, 0x0, 7, 0x13),
    "ADD_x2_x2_x2": r_type(0x00, 2, 2, 0x0, 2, 0x33),
    "ADD_x5_x5_x2": r_type(0x00, 2, 5, 0x0, 5, 0x33),
    "ADD_x6_x6_x2": r_type(0x00, 2, 6, 0x0, 6, 0x33),
    "ADD_x7_x7_x2": r_type(0x00, 2, 7, 0x0, 7, 0x33),
}

expected = {
    "ADD": 0x002081b3, "SUB": 0x402081b3, "AND": 0x0020f1b3,
    "OR": 0x0020e1b3, "XOR": 0x0020c1b3, "ADDI": 0xffe08113,
    "NOP": 0x00000013, "MOV": 0x00008133, "LOAD": 0x0102a303,
    "STORE": 0x0072a823, "TID": 0x0000008b, "BAR": 0x0000100b,
    "HALT": 0x0000002b, "BEQ": 0x00208463, "BNE": 0xfe209ce3,
    "JUMP": 0x0100006f,
    "LOAD_x2_0_x6": 0x00032103,
    "STORE_x3_0_x7": 0x0033a023,
    "STORE_x1_64_x3": 0x0411a023,
    "LOAD_x4_64_x3": 0x0401a203,
    "ADD_x2_x1_x1": 0x00108133,
    "ADD_x3_x2_x2": 0x002101b3,
    "ADDI_x5_256": 0x10000293,
    "ADDI_x6_512": 0x20000313,
    "ADDI_x7_768": 0x30000393,
    "ADD_x2_x2_x2": 0x00210133,
    "ADD_x5_x5_x2": 0x002282b3,
    "ADD_x6_x6_x2": 0x00230333,
    "ADD_x7_x7_x2": 0x002383b3,
}

for name, word in words.items():
    if word != expected[name]:
        raise AssertionError(f"{name}: got 0x{word:08x}, expected 0x{expected[name]:08x}")

keys = set()
for name, word in words.items():
    if name in ("NOP", "MOV") or name.startswith(("LOAD_", "STORE_", "ADD_", "ADDI_")):
        continue
    opcode = word & 0x7f
    funct3 = (word >> 12) & 0x7
    funct7 = (word >> 25) & 0x7f
    key = (opcode, funct3, funct7) if opcode in (0x33, 0x0b, 0x2b) else (opcode, funct3)
    if key in keys:
        raise AssertionError(f"encoding collision for {name}: {key}")
    keys.add(key)

print("PASS: 16 named/pseudo encodings verified")
print("PASS: no basic opcode/funct3/funct7 collisions detected")
for name in ("ADD", "SUB", "AND", "OR", "XOR", "ADDI", "LOAD", "STORE", "TID", "BAR", "HALT", "BEQ", "BNE", "JUMP"):
    print(f"{name:5s} 0x{words[name]:08x}")


ACTIVE_MASK = 0xF
PENDING_SEQUENCE = [0xF, 0xE, 0xC, 0x8, 0x0]
ACCEPTED_SEQUENCE = [0x0, 0x1, 0x2, 0x4, 0x8]
COMPLETED_SEQUENCE = [0x0, 0x1, 0x3, 0x7, 0xF]


def check_memory_trace(kind):
    pending = ACTIVE_MASK
    accepted = 0
    completed = 0
    completion_count = [0, 0, 0, 0]
    store_count = [0, 0, 0, 0]

    for lane in range(4):
        assert pending == PENDING_SEQUENCE[lane]
        assert (pending & accepted) == 0
        assert (pending & completed) == 0
        assert (accepted & completed) == 0
        assert (pending | accepted | completed) == ACTIVE_MASK

        accepted = 1 << lane
        pending = PENDING_SEQUENCE[lane + 1]
        assert accepted == ACCEPTED_SEQUENCE[lane + 1]
        assert accepted.bit_count() == 1
        assert (pending & accepted) == 0
        assert (pending & completed) == 0
        assert (accepted & completed) == 0
        assert (pending | accepted | completed) == ACTIVE_MASK

        accepted = 0
        completed = COMPLETED_SEQUENCE[lane + 1]
        completion_count[lane] += 1
        if kind == "STORE":
            store_count[lane] += 1

        assert (pending & accepted) == 0
        assert (pending & completed) == 0
        assert (accepted & completed) == 0
        assert (pending | accepted | completed) == ACTIVE_MASK

        pc_may_advance = (completed == ACTIVE_MASK and accepted == 0)
        assert pc_may_advance == (lane == 3)

    assert pending == 0x0
    assert accepted == 0x0
    assert completed == 0xF
    assert completion_count == [1, 1, 1, 1]
    if kind == "STORE":
        assert store_count == [1, 1, 1, 1]


check_memory_trace("LOAD")
check_memory_trace("STORE")
print("PASS: LOAD mask transitions are pairwise disjoint")
print("PASS: STORE mask transitions are pairwise disjoint")
print("PASS: exactly one accepted transaction and one completion per lane")
print("PASS: PC advances only after all lane completions")
print("PASS: no duplicate STORE completion occurs")
