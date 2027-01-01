# LISA reference model

Each step covers one rising edge, including fetch and decode in EXEC. The four lanes share PC and instruction. The memory model stores aligned 32-bit words indexed by byte address. Missing data and initial registers default to zero for reproducibility. Programs should initialize their inputs explicitly. Branch and jump encodings still fault.

Run `python3 model/lisa.py` from the root for the STORE → BAR → LOAD trace. Each line shows post-edge state. Pass ready=False to delay acceptance or response=False to delay completion in WAIT. A store changes RAM only on acknowledgment. Reset discards an outstanding operation and keeps completed memory writes. External RAM must suppress stale responses. The model cannot validate that hardware contract.

## Reference run

`python3 model/check.py` reads the hexadecimal programs in docs/INSTRUCTION_EXAMPLES.md and compares memory masks against docs/VIRTUAL_SIMULATION.md. Delayed runs assert ready every third edge and response availability every fourth edge, starting at edge zero.

| Program | Normal edges through HALT | Delayed edges | Result |
|---|---:|---:|---|
| Thread arithmetic | 4 | 4 | x3 = 0, 4, 8, 12 |
| Preloaded vector pointers | 34 | 60 | 110, 220, 330, 440 |
| Self-contained vector sum | 43 | 72 | 110, 220, 330, 440 |
| Shared memory and BAR | 26 | 42 | x4 = 0, 1, 2, 3 |

The checks also cover the five register ALU operations, a fault before a misaligned store, reset with an accepted store, x0 and illegal instruction handling. A production RTL comparison remains future work.

## Phase 4.1 — Lane participation

Run `python3 model/check.py` from the repository root. The additional 32 runs cover every four-bit mask with normal and delayed memory.

Use `Lisa(program, active_mask=0b0011)` to enable lanes 0 and 1. This test override applies after construction. Reset restores 1111. Keep the mask stable during execution. No ISA instruction changes it.

- ALU, ADDI and TID writes require an active lane and nonzero rd.
- LOAD and STORE snapshot the mask at issue. Only participating lanes undergo alignment checks and enter pending. Responses use the accepted lane. An empty mask retires at CHECK without touching memory.
- Fetch, illegal instruction detection, BAR and HALT remain global even for 0000. The shared PC still advances sequentially.
- The [overview](../diagrams/phase3/00-Datapath.svg) reserves comparator and PC selection logic for future branches. Divergence and reconvergence are outside this model.
