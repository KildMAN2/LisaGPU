"""LISA, four lanes. One call to step samples one rising edge."""
import operator

MASK = 0xffffffff
OPS = {(0, 0): operator.add, (0, 32): operator.sub,
       (7, 0): operator.and_, (6, 0): operator.or_, (4, 0): operator.xor}


class Lisa:
    def __init__(self, program, memory=None, *, active_mask=0b1111):
        if type(active_mask) is not int or not 0 <= active_mask <= 15:
            raise ValueError("active_mask must be a four-bit integer")
        self.program = list(program)
        self.memory = {} if memory is None else memory
        self.reset()
        self.active_mask = active_mask  # Test override after reset.

    def reset(self):
        self.active_mask = 0b1111
        self.pc = self.pending = self.accepted = self.completed = 0
        self.state = 'EXEC'
        self.reg = [[0] * 32 for _ in range(4)]
        self.request = None
        self.fault = None

    def retire(self):
        self.pc = (self.pc + 4) & MASK
        self.state = 'EXEC'

    def fail(self, reason):
        self.state = 'FAULT'
        self.fault = reason

    def step(self, ready=True, response=True, reset=False):
        """response is the RAM completion signal, sampled only in WAIT."""
        if reset:
            self.reset()
            return
        if self.state in ('HALTED', 'FAULT'):
            return
        if self.state == 'BAR':
            # Only EXEC can enter BAR and all memory instructions block.
            self.retire()
            return
        if self.state == 'CHECK':
            if any(a & 3 for i, a in enumerate(self.address) if self.participants & (1 << i)):
                self.fail('MISALIGNED_MEMORY')
                return
            self.pending = self.participants
            if not self.pending:
                self.retire()
                return
            self.state = 'REQUEST'
            return
        if self.state == 'REQUEST':
            if ready:
                bit = self.pending & -self.pending
                lane = bit.bit_length() - 1
                self.request = (lane, self.address[lane], self.data[lane])
                self.pending ^= bit
                self.accepted = bit
                self.state = 'WAIT'
            return
        if self.state == 'WAIT':
            if not response:
                return
            lane, addr, data = self.request
            if self.store:
                self.memory[addr] = data
            elif self.rd:
                self.reg[lane][self.rd] = self.memory.get(addr, 0) & MASK
            self.completed |= self.accepted
            self.accepted = 0
            self.request = None
            if self.pending:
                self.state = 'REQUEST'
            else:
                self.retire()
            return

        self.completed = 0
        if self.pc // 4 >= len(self.program):
            self.fail('FETCH_OUT_OF_RANGE')
            return
        w = self.program[self.pc // 4]
        op, rd, f = w & 127, w >> 7 & 31, w >> 12 & 7
        a, b, hi = w >> 15 & 31, w >> 20 & 31, w >> 25
        imm = ((hi << 5) | rd) if op == 35 else w >> 20
        imm = (imm ^ 2048) - 2048
        if w == 0x2b:
            self.state = 'HALTED'
        elif w == 0x100b:
            self.state = 'BAR'
        elif op in (3, 35) and f == 2:
            self.participants = self.active_mask
            self.rd, self.store = rd, op == 35
            self.address = [(r[a] + imm) & MASK for r in self.reg]
            self.data = [r[b] for r in self.reg]
            self.state = 'CHECK'
        else:
            for i, r in enumerate(self.reg):
                if op == 51 and (f, hi) in OPS:
                    value = OPS[f, hi](r[a], r[b])
                elif op == 19 and f == 0:
                    value = r[a] + imm
                elif w & ~(31 << 7) == 11:
                    value = i
                else:
                    self.fail('ILLEGAL_INSTRUCTION')
                    return
                if rd and self.active_mask & (1 << i):
                    r[rd] = value & MASK
            self.retire()


if __name__ == '__main__':
    core = Lisa([0x8b, 0x108133, 0x2101b3, 0x0411a023, 0x100b, 0x0401a203, 0x2b])
    print('edge pc state pending accepted completed x4 (after edge)')
    for edge in range(100):
        core.step()
        print(edge, core.pc, core.state, f'{core.pending:04b}', f'{core.accepted:04b}',
              f'{core.completed:04b}', [r[4] for r in core.reg])
        if core.state in ('HALTED', 'FAULT'):
            break
