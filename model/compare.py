"""Run with python3 model/compare.py from the repository root."""
import re
from pathlib import Path
from lisa import Lisa
from pipeline import Pipeline


def run(cls, words, stalled, preload=False, mask=15):
    m = cls(words, active_mask=mask)
    for i, row in enumerate(m.reg):
        m.memory[256 + 4*i] = 10*(i+1)
        m.memory[512 + 4*i] = 100*(i+1)
        if preload:
            row[5:8] = [256 + 4*i, 512 + 4*i, 768 + 4*i]
    for edge in range(500):
        m.step(ready=not stalled or edge % 3 == 0,
               response=not stalled or edge % 4 == 0)
        if m.state in ('HALTED', 'FAULT'):
            return edge+1, (m.state, m.fault, m.pc, m.reg, m.memory)
    raise TimeoutError(cls.__name__)


def compare(words, stalled=False, preload=False, mask=15):
    a, b = [run(cls, words, stalled, preload, mask) for cls in (Lisa, Pipeline)]
    assert a[1] == b[1], (words, a, b)
    return a[0], b[0]


if __name__ == '__main__':
    docs = Path(__file__).resolve().parents[1] / 'docs'
    examples = (docs / 'INSTRUCTION_EXAMPLES.md').read_text().split('\n## ')
    print('Example | normal A/B | delayed A/B')
    for n in range(1, 5):
        words = [int(w, 16) for w in re.findall(r'`(0x[0-9A-Fa-f]{8})` *\|', examples[n])]
        assert words and run(Lisa, words, False, n == 2)[1][0] == 'HALTED'
        print(n, compare(words, False, n == 2), compare(words, True, n == 2))

    # RAW, load-use, illegal opcode, misalignment, fetch fault and HALT squash.
    for mask in (0, 5, 15):
        for words in ([0x8b, 0x108133, 0x2b], [0x10002083, 0x108133, 0x2b],
                      [0xffffffff, 0x8b], [0x202083, 0x2b], [], [0x2b, 0x8b]):
            compare(words, True, mask=mask)
    p = Pipeline([0x8b, 0x2b])
    p.step()
    p.step()
    assert p.wb is not None and p.reg[3][1] == 0
    p.step(reset=True)
    assert p.wb is p.ex is None and p.fetch_pc == p.pc == 0
    assert compare([0x8b, 0x108133, 0x2b]) == (3, 5)
    print('PASS')
