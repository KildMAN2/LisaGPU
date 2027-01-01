# LISA | Phase 3 hardware schematics

![Shared fetch, replicated execution and serialized data memory](00-Datapath.svg)

[Open the single-sheet datapath](00-Datapath.svg) · [Download the twelve supporting sheets (PDF)](LISA.pdf) · [Editable lane diagram](02-Lane.svg)

![Four-lane core](01-Processor.svg)

## Phase 4.1 — Active mask

The bottom panel of sheet 00 adds register gating and memory participation. Dashed branch blocks are future design options. The twelve supporting sheets and PDF show the reset configuration (1111). For partial masks, substitute the issue mask for the initial pending bits and skip inactive addresses. See [model semantics and tests](../../model/README.md#phase-41--lane-participation).

## Sheet index

- [01 · Processor](01-Processor.svg)
- [02 · Lane](02-Lane.svg)
- [03 · Arbiter](03-Arbiter.svg)
- [04 · Controller](04-Controller.svg)
- [05 · Enables](05-Enables.svg)
- [06 · Handshake](06-Handshake.svg)
- [07 · ADD](07-ADD.svg)
- [08 · ADDI](08-ADDI.svg)
- [09 · TID](09-TID.svg)
- [10 · LOAD](10-LOAD.svg)
- [11 · STORE](11-STORE.svg)
- [12 · BAR](12-BAR.svg)

## Reading the drawings

Named nets connect across sheets. The blue broadcast bundles instruction fields and control signals. Shared ImmGen is drawn again on sheet 02 for context. Each rising edge samples enables. Reset takes priority, clears transaction state and PC, and requires the memory endpoint to discard stale responses. Only x0 is assumed to read zero.

| Instruction | ALU inputs | Result select | Retirement |
|---|---|---|---|
| ADD, SUB, AND, OR, XOR | rs1, rs2 | 0 | EXEC |
| ADDI | rs1, signed I | 0 | EXEC |
| TID | bypass | 2 | EXEC |
| LOAD | rs1, signed I | 1 | last response |
| STORE | rs1, signed S | disabled | last acknowledgment |
| BAR | idle | disabled | BAR when idle |
| HALT or illegal | idle | disabled | hold PC until reset |

For an aligned LOAD or STORE, CHECK initializes pending to 1111. Any nonzero low address bits across the four lanes cause FAULT before any transfer. REQUEST drives valid and holds the selected lane, direction, address and data stable through acceptance. WAIT accepts a response only from a later edge. The selected lane register identifies the sole outstanding transfer. A write to x0 is suppressed without suppressing completion.

## Virtual simulation from reset

Read each row as one instruction, with results in lane order 0 through 3. Start at byte PC 0 with memory ready. Only x0 needs a known initial value.

| PC | Instruction | Expected effect |
|---|---|---|
| 0 | `TID x1` | Writeback input 2 gives x1 = [0, 1, 2, 3] |
| 4 | `ADD x2,x1,x1` | Input 0 gives x2 = [0, 2, 4, 6] |
| 8 | `ADD x3,x2,x2` | x3 = [0, 4, 8, 12] |
| 12 | `STORE x2,64(x3)` | Write [0, 2, 4, 6] to byte addresses [64, 68, 72, 76]. Hold PC through the last acknowledgment edge. |
| 16 | `BAR` | Advance once the memory interface is idle. All four lanes share this PC. |
| 20 | `LOAD x4,64(x3)` | Input 1 restores [0, 2, 4, 6] to x4, one lane per response. |
| 24 | `XOR x5,x4,x2` | Expect four zeros. |
| 28 | `HALT` | Hold PC at 28. |

For a fault check, replace the STORE offset with 66. The alignment check must stop execution before the first request. No word may change.

## Worked LOAD timing

Illustrative edge trace for LOAD x4,64(x3) with x3 = 4 × lane ID. Masks show state after each edge, lane 0 at right. Assume immediate request readiness and a response one cycle later.

| Edge | Event | Pending | Accepted | Completed | Register effect |
|---|---|---|---|---|---|
| C0 | EXEC → CHECK | 0000 | 0000 | 0000 | — |
| C1 | aligned | 1111 | 0000 | 0000 | — |
| C2 | accept 64 | 1110 | 0001 | 0000 | — |
| C3 | response | 1110 | 0000 | 0001 | lane 0 writes x4 |
| C4 | accept 68 | 1100 | 0010 | 0001 | — |
| C5 | response | 1100 | 0000 | 0011 | lane 1 writes x4 |
| C6 | accept 72 | 1000 | 0100 | 0011 | — |
| C7 | response | 1000 | 0000 | 0111 | lane 2 writes x4 |
| C8 | accept 76 | 0000 | 1000 | 0111 | — |
| C9 | final response | 0000 | 0000 | 1111 | lane 3 writes x4 and PC advances |

This proposal uses the final response edge for retirement. C10 begins the next instruction. An extra wait cycle shifts retirement to C10. There is no dedicated completion state. BAR is an explicit idle check for one lockstep group. Branches and jumps remain deferred.

## Rebuild

Edit the standalone overview `00-Datapath.svg` directly. It is separate from the generated PDF. For sheets 01–12, run `python render.py` from this folder with Python 3, PyMuPDF, Pillow, Inkscape and DejaVu Sans installed. The script regenerates the SVGs, PNGs, PDF and local archive. Edit the generator for persistent changes. These are design drawings and hand traces. RTL simulation remains pending.
