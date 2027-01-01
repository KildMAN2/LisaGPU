"""Three-stage timing model. Reuse Lisa for ISA semantics and blocking memory."""
from lisa import Lisa, MASK


class Pipeline(Lisa):
    def reset(self):
        super().reset()
        self.fetch_pc = 0
        self.ex = self.wb = None

    def step(self, ready=True, response=True, reset=False):
        if reset:
            self.reset()
            return
        if self.state in ('HALTED', 'FAULT'):
            return

        # WB first models write-through to EX, including both store operands.
        if self.wb is not None:
            self.__dict__.update(vars(self.wb))
            self.wb = None
        if self.state in ('HALTED', 'FAULT'):
            self.ex = None
            return
        if self.state != 'EXEC':
            # CHECK, REQUEST, WAIT or BAR. Hold the front end through completion.
            super().step(ready, response)
            return

        if self.ex is not None:
            assert self.ex == self.pc
            # Snapshot only private state. Lisa never mutates memory in EXEC.
            result = Lisa([])
            for key in vars(result):
                setattr(result, key, getattr(self, key))
            result.reg = [row[:] for row in self.reg]
            result.step()
            self.wb = result

        # Immutable, zero-wait instruction memory: carry PC as instruction tag.
        self.ex = self.fetch_pc
        self.fetch_pc = (self.fetch_pc + 4) & MASK
