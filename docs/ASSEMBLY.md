# LISA • Steps 3 and 4

## Step 3 — Follow one instruction

[Baseline datapath](../diagrams/phase3/00-Datapath.svg) · [Detailed lane diagrams](../diagrams/phase3/README.md)

![Three-stage pipeline](../diagrams/phase3/13-Pipeline.svg)

Model A executes one shared instruction at a time. Model B overlaps fetch, decode/execute and writeback. Four lanes read private registers using shared instruction fields. The B operand selector uses a register or the decoded immediate. A store keeps the register value as its data while the ALU adds the offset to the base.

In B, writeback precedes operand reads in the model. Hardware needs the equivalent register timing or bypass for matching nonzero destinations, including store data. During blocking memory service or BAR the controller retains the older operation and holds younger work. A halt or fault discards younger work.

## Step 4 — Run the Assembly demo

From the repository root with Python 3.10 or later, run

```sh
python3 model/run.py programs/memory_barrier.asm --trace --hex barrier.hex
python3 model/run.py programs/vector_add.asm --delayed --trace
python3 model/check_assembly.py
```

The program is written in LISA Assembly. Python assembles each instruction into a 32-bit word and simulates the resulting words. The HEX export contains one word per line. Use `--arch A` or `--arch B` to isolate a model. Branches and jumps are deferred.

### Walkthrough for Amnon

[Open the barrier program](../programs/memory_barrier.asm). Predict the results before checking the trace.

| PC (bytes) | Instruction | Expected effect across lanes 0–3 |
|---:|---|---|
| 0 | TID x1 | x1 receives 0, 1, 2, 3 |
| 4 | ADD x2, x1, x1 | x2 receives 0, 2, 4, 6 |
| 8 | ADD x3, x2, x2 | x3 receives byte offsets 0, 4, 8, 12 |
| 12 | STORE x1, 64(x3) | The arbiter writes each ID to its own address, 64, 68, 72 or 76 |
| 16 | BAR | All four lanes synchronize after the blocking stores |
| 20 | LOAD x4, 64(x3) | Each lane reads its ID back into x4 |
| 24 | HALT | Execution stops at PC 24 |

With one lockstep group and blocking stores, this example checks barrier sequencing. It cannot demonstrate independent groups arriving at different times.

### Measured model cycles through halt

| Assembly program | A | B | A delayed | B delayed |
|---|---:|---:|---:|---:|
| thread_id | 4 | 6 | 4 | 6 |
| vector_preloaded | 34 | 36 | 60 | 61 |
| vector_add | 43 | 45 | 72 | 73 |
| memory_barrier | 26 | 28 | 42 | 43 |
| arithmetic | 5 | 7 | 5 | 7 |
| logic | 6 | 8 | 6 | 8 |

Delayed runs allow requests every third cycle and responses every fourth cycle starting at cycle zero. The pipeline shifts when requests reach those slots. Both models serialize memory accesses. B takes more cycles here. Clock frequency and area remain unmeasured.

The vector fixture puts 10, 20, 30, 40 at byte addresses 256–268 and 100, 200, 300, 400 at 512–524 in four-byte steps. The preloaded variant also initializes x5–x7. Check for 110, 220, 330, 440 at 768–780.

The checker compares the original four programs with documented encodings, compares final PC, registers and memory across models, and checks program-specific expected values. Both models share ISA logic. These are architectural simulations. Independent RTL verification remains a later lab task.
