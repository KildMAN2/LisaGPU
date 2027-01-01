# LISA | Two implementation options

Both use one shared instruction stream, four private register files, four ALUs and a single blocking data port. The [baseline specification](ARCHITECTURE.md) still governs option A. Option B is an executable timing proposal. Neither result measures silicon speed.

## A · Non-pipelined [reference](../model/lisa.py)

```mermaid
flowchart TD
    PC[Shared PC] --> I[Fetch and decode]
    I --> X[Four register files and ALUs]
    X -->|ALU or TID| W[Lane writeback]
    X -->|Addresses and store data| M[Blocking arbiter]
    M -->|Load response| W
    M -->|Final store completion| PC
    W -->|Instruction complete| PC
```

One arithmetic instruction completes per cycle. Memory holds the PC until all participating lanes finish. Use this version to bring up RTL and check the memory protocol.

## B · Three-stage [pipeline](../model/pipeline.py)

```mermaid
flowchart TD
    F[IF · Fetch PC and instruction] --> R[IF/EX valid and PC]
    R --> E[EX · Decode and execute across four lanes]
    E --> Q[EX/WB valid, results and memory operands]
    Q --> W[WB · Commit or service memory]
    W -->|Same-cycle write-through| E
    W -->|Hold on memory or BAR| F
    W -->|Hold younger instruction| R
```

- IF assumes immutable zero-wait instruction memory. The model carries a PC tag and looks up the word in EX. A real synchronous memory may require different scheduling.
- EX computes a private next-state snapshot. In RTL carry the destination, lane enables, values, addresses, store data and control bits across EX/WB. The snapshot is a software convenience.
- WB commits before EX reads operands. Implement write-through or bypass for both sources per enabled lane, excluding x0. A dependent ADD can consume the previous ADD immediately.
- Memory enters CHECK in WB. Freeze IF and EX through the final response, including that edge. The arbiter continues progressing. A dependent instruction resumes the next cycle. BAR also holds the front end through retirement.
- HALT or fault in WB discards younger work. Reset clears both valid slots. No branch prediction or divergent control flow.

## Reproduce the comparison

Run `python3 model/check.py` then `python3 model/compare.py` from the repository root with assertions enabled. The [programs](INSTRUCTION_EXAMPLES.md) use identical initial state for each pair. Compare terminal state, fault, architectural PC, all registers and memory. B reuses A's instruction semantics, so this tests scheduling and is not an independent ISA verification.

| Program | A cycles | B cycles | A delayed | B delayed |
|---|---:|---:|---:|---:|
| Thread arithmetic | 4 | 6 | 4 | 6 |
| Vector addition | 34 | 36 | 60 | 61 |
| Self-contained vector addition | 43 | 45 | 72 | 73 |
| Shared memory and BAR | 26 | 28 | 42 | 43 |

Counts include HALT. B adds two fill cycles with always-ready memory. Delayed runs assert ready every third edge and response every fourth, starting at edge zero. Different arrival phases change the number of waiting cycles.

## Decision for the lab

Keep A as the initial RTL target. Evaluate B with the same memory, library, clock constraints and workloads. Compare elapsed time (cycles / achievable frequency), area and timing slack. For 34 versus 36 cycles, B needs a frequency increase above 36/34 − 1 ≈ 5.88% to win. Check the WB-to-EX bypass path before assuming that gain. Both designs retain serialized memory.
