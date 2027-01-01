"""Check the documented machine words and compare masks with the hand traces."""
import re
from pathlib import Path
from lisa import Lisa

docs = Path(__file__).resolve().parents[1] / 'docs'
examples = (docs / 'INSTRUCTION_EXAMPLES.md').read_text().split('\n## ')
traces = (docs / 'VIRTUAL_SIMULATION.md').read_text()


def program(n):
    return [int(w, 16) for w in re.findall(r'`(0x[0-9A-Fa-f]{8})` *\|', examples[n])]


for n in (1, 2, 3, 4):
    for stalled in (False, True):
        m = Lisa(program(n))
        for i, r in enumerate(m.reg):
            m.memory[256+4*i] = 10*(i+1)
            m.memory[512+4*i] = 100*(i+1)
            if n == 2:
                r[5:8] = [256+4*i, 512+4*i, 768+4*i]
        for edge in range(200):
            m.step(ready=not stalled or edge % 3 == 0,
                   response=not stalled or edge % 4 == 0)
            if m.state == 'HALTED':
                break
        assert m.state == 'HALTED', (n, m.fault)
        if n in (2, 3):
            assert [m.memory[768+4*i] for i in range(4)] == [110, 220, 330, 440]
        else:
            assert [r[3] for r in m.reg] == [0, 4, 8, 12]
        if n == 4:
            assert [r[4] for r in m.reg] == list(range(4))
        print('Example', n, 'stalls', stalled, 'edges', edge+1)

for op, word in [('LOAD', 0x2a203), ('STORE', 0x33a023)]:
    m = Lisa([word])
    rows = traces.split('## Four-Lane '+op)[1].split('\n## ')[0]
    masks = re.findall(r'\| C\d+ \| ([01]{4}) \| ([01]{4}) \| ([01]{4})', rows)
    assert len(masks) == (10 if op == 'LOAD' else 9)
    if op == 'STORE':
        m.step()
    for j, row in enumerate(masks):
        m.step()
        assert (m.pending, m.accepted, m.completed) == tuple(int(x,2) for x in row)
        assert m.pc == (4 if j == len(masks)-1 else 0)

m = Lisa([0x8b, 0x10a023])
for _ in range(3):
    m.step()
assert m.fault == 'MISALIGNED_MEMORY' and not m.memory
m = Lisa([0x2023])
for _ in range(3):
    m.step()
assert m.accepted == 1
m.step(reset=True)
assert not m.memory and not m.accepted and m.pc == 0
m = Lisa([0x13, 0x2003, 0xffffffff])
for _ in range(12):
    m.step()
assert m.pc == 8 and m.fault == 'ILLEGAL_INSTRUCTION' and all(r[0]==0 for r in m.reg)
for f, expected in [(0, 12), (7, 1), (6, 11), (4, 10), (0x40000, 6)]:
    m = Lisa([0x2081b3 | (f << 12)])
    for r in m.reg:
        r[1:3] = [9, 3]
    m.step()
    assert all(r[3] == expected for r in m.reg)
print('PASS: documented masks, PC, alignment, reset, x0, illegal opcode and ALU')

# TID x1, ADDI x2,x1,1, STORE x2,0(x5), LOAD x4,0(x5), BAR, HALT
for mask in range(16):
    for stalled in (False, True):
        m = Lisa([0x8b, 0x108113, 0x22a023, 0x2a203, 0x100b, 0x2b],
                 active_mask=mask)
        expected = [r.copy() for r in m.reg]
        memory = {}
        for i, r in enumerate(m.reg):
            active = mask & (1 << i)
            addr = 64 + 4*i
            r[5] = addr if active else addr + 1
            r[1] = r[2] = r[4] = 99
            expected[i] = r.copy()
            if active:
                expected[i][1:3] = [i, i+1]
                expected[i][4] = memory[addr] = i+1
        requests = []
        for edge in range(150):
            prev = m.state
            m.step(ready=not stalled or edge % 3 == 0,
                   response=not stalled or edge % 4 == 0)
            if prev == 'REQUEST' and m.state == 'WAIT':
                requests.append(m.request[0])
            assert not (m.pending | m.accepted | m.completed) & ~mask
            if m.state == 'HALTED':
                break
        assert m.state == 'HALTED' and m.pc == 20, (mask, m.fault)
        assert requests == [i for i in range(4) if mask & (1 << i)] * 2
        assert m.reg == expected and m.memory == memory, mask
        m.step(reset=True)
        assert m.active_mask == 15

m = Lisa([0xffffffff], active_mask=0)
m.step()
assert m.fault == 'ILLEGAL_INSTRUCTION'
print('PASS: all 16 masks with and without stalls, reset and empty-mask decode')
