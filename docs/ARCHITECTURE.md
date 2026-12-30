# LISA Architecture Specification

**Status:** Phase 1 - architectural research and baseline decisions  
**Scope:** 32-bit minimal SIMT core for academic RTL and VLSI study  
**Implementation status:** No RTL, synthesis, timing, area, or layout results exist yet. Phase 2 ISA encoding is specified in [ISA.md](ISA.md).

## 1. Objective

LISA is a minimal Single Instruction, Multiple Threads (SIMT) processor inspired by a RISC-V-style datapath. It is not a reduced software clone of a commercial GPU. It is a small hardware experiment that demonstrates:

- lockstep execution from one shared PC;
- one private register file and ALU per thread lane;
- thread-local register values and thread-local memory addresses;
- shared instruction fetch and decode;
- serialized access to shared data memory;
- explicit barrier synchronization;
- deterministic reset and stall behavior.

The architecture is intentionally simple enough for RTL implementation and laboratory synthesis before adding scale or complexity.

## 2. Phase 1 Constraints

| Parameter | Phase 1 baseline | Status |
|---|---:|---|
| Thread count | 4 | Provisional |
| Execution lane count | 4 | Provisional |
| Data width | 32 bits | Provisional |
| PC width | 32 bits | Provisional |
| Instruction width | 32 bits | Provisional |
| Registers per thread | 32 | Provisional |
| Pipeline | None | Baseline |
| PC model | One shared PC | Baseline |
| Data memory | One 32-bit port | Baseline |
| Instruction memory | Separate read-only interface | Baseline |
| Memory latency | Variable, explicitly acknowledged | Baseline |
| Divergent branch control | Not implemented | Deferred |

No 8-lane, 16-bit, or 16-register decision is made until Phase 1 alternatives have been reviewed in `DESIGN_DECISIONS.md`.

## 3. Critical Architecture Evaluation

### 3.1 Shared instruction stream versus independent PCs

The shared-PC design is valid for the initial lockstep processor because all participating threads execute the same instruction. It minimizes fetch and decode hardware and makes a barrier straightforward.

It is not, by itself, a complete SIMT model. Independent branch decisions require active-thread masks, reconvergence stacks, or equivalent scheduling state. LISA therefore intentionally defers control-flow divergence. A shared PC does not prevent branches from being added later, but a branch will require lane enable masks and a reconvergence mechanism before thread-specific PC values can be supported.

### 3.2 Private register files versus one wide register file

Four private register files make lane ownership explicit and reduce cross-lane read/multiplex logic. Each lane reads and writes only one private bank. The likely cost is 4 times the storage of one lane plus writeback control.

One combined 4-thread register file could reduce physical storage fragmentation, but it would require wider addressing and multiplexing for lane-local reads. For RTL readability and first-stage verification, private banks are recommended.

### 3.3 Blocking memory versus decoupled loads

A blocking load/store model prevents the next instruction from advancing until all required lane transactions complete. This is easy to reason about and easy to verify, but it has poor throughput. Once data memory latency exceeds one cycle, each lane spends long periods blocked even if register arithmetic could continue.

A decoupled LSU is more scalable, but it requires pending load tags, writeback ordering, out-of-order request completion handling, and a precise memory-fence/barrier model. These structures are unnecessary for the initial processor.

### 3.4 Lockstep arithmetic versus independent threads

Lockstep arithmetic is the cheapest initial model: one decoder and control unit emit one operation, and all lanes execute it. Independent instruction scheduling could improve utilization but requires a warp/thread scheduler and active-thread state. It should not be included unless the project later changes from a core into a scheduled GPU-style datapath.

## 4. High-Level Architecture

```mermaid
flowchart LR
    PC[PC Register - 32-bit] --> PCA[PC + 4]
    PCA --> PCMUX[Next PC Mux]
    PCMUX --> PC

    PC --> IMEM[Instruction Memory - 32-bit read port]
    IMEM --> DEC[Instruction Decoder]
    DEC --> CU[Shared Control Unit]

    CU --> IGEN[Immediate Generator]
    CU --> L0SEL[Lane Operand Muxes]

    subgraph ThreadExecution[Thread Execution]
        T0[Lane 0 - 32 regs and 32-bit ALU]
        T1[Lane 1 - 32 regs and 32-bit ALU]
        T2[Lane 2 - 32 regs and 32-bit ALU]
        T3[Lane 3 - 32 regs and 32-bit ALU]
    end

    DEC --> L0SEL
    IGEN --> L0SEL
    L0SEL --> T0
    L0SEL --> T1
    L0SEL --> T2
    L0SEL --> T3

    T0 --> ARB[Memory Arbiter]
    T1 --> ARB
    T2 --> ARB
    T3 --> ARB

    ARB --> DMEM[Shared Data Memory - 32-bit single-port]
    DMEM --> ARB
    ARB --> T0
    ARB --> T1
    ARB --> T2
    ARB --> T3

    CU --> BAR[Barrier Controller]
    BAR --> CU
    ARB --> BAR
```

A lane is structurally private for register storage and ALU execution, but instruction, PC, memory, and barrier resources remain shared.

## 5. Execution Model

At each normal instruction cycle:

1. The PC supplies the instruction address.
2. Instruction memory returns one 32-bit instruction.
3. The shared decoder identifies the opcode and fields.
4. Shared control produces lane-independent control signals.
5. Each lane reads its private register values.
6. Every lane executes the same ALU operation or generates a memory request.
7. ALU results are written to lane-private registers.
8. Memory transactions are arbitrated and completed before PC advance.
9. BAR waits for both lane arrival and prior memory completion.
10. The PC advances by 4 for a normal instruction.

Arithmetic and control instructions execute in one processor step, subject to reset and stall state. Loads and stores require one or more memory cycles for each lane request.

## 6. Thread and Lane Semantics

Lane `i` corresponds to thread `i` in the initial implementation:

```text
lane = thread ID = 0, 1, 2, or 3
```

The Thread ID is generated combinationally and may be represented as a parameterized constant per lane. It is not required to be stored in the register file. TID instructions copy the lane's local constant into the destination register.

Example:

```asm
TID x1
ADD x2, x1, x1
```

Lane outputs:

| Lane | TID | `x1 + x1` |
|---:|---:|---:|
| 0 | 0 | 0 |
| 1 | 1 | 2 |
| 2 | 2 | 4 |
| 3 | 3 | 6 |

The different values do not come from independent instructions or per-thread decoders. They come from lane-private register reads and lane constants applied to a shared decoded operation.

## 7. Data Memory and Addressing

All addresses are byte addresses. A 32-bit word access is aligned when:

```text
(address[1:0] == 2'b00)
```

The effective address is:

```text
effective_address = lane_rs1_value + sign_extended_offset
```

The initial interface should use explicit request and response handshakes. The processor must hold PC and state stable until all required lane operations complete.

The memory arbiter should maintain:

- pending request valid;
- selected lane;
- completed lane mask;
- accepted request state;
- response pending state;
- load writeback lane/data;
- store transaction state.

A STORE that was accepted must not be presented again. The accepted transaction is removed from the request queue and marked complete only after the memory response or cycle-level acknowledgment is observed.

## 8. Barrier Semantics

For Phase 1, every active thread executes a BAR together because the PC and lane enable masks are shared. The barrier is therefore a lockstep phase boundary.

A BAR may release only when:

```text
all participating lanes arrived AND all prior memory transactions completed
```

BAR does not itself implement memory coherency beyond the blocking memory model. It is a sequencing primitive that confirms all lane executions reached the barrier and that previous memory requests returned.

A dedicated controller is unnecessary in the initial architecture. Under shared-PC lockstep execution, every lane encounters BAR together; BAR holds PC advancement until prior memory operations complete. Future independent thread groups would require a per-group arrival mask and reconvergence state.

## 9. Initial ISA Scope

### Strictly required for meaningful arithmetic/SIMT examples

- ADD
- SUB
- AND
- OR
- XOR
- LOAD
- STORE
- TID
- BAR

### Strongly recommended

- ADDI

ADDI is not required to prove arithmetic or memory operation, but without a constant-generation method it is difficult to initialize addresses and small constants.

### Encodable with existing instructions

- MOV: `ADD rd, rs1, x0`
- NOP: `ADD x0, x0, x0` if register zero is permanently hardwired

### Deferred

- BEQ and BNE: Phase 9; require branch comparisons and future active-lane handling
- JUMP: Phase 9; require PC-relative or absolute next-PC selection
- HALT: useful only as test or debugging support
- LUI: low initial utility and deferred until 32-bit constant construction is required

## 10. Stall and Reset Invariants

The PC advances only when:

- the instruction is decoded;
- no memory transaction is pending;
- no barrier release is pending;
- no reset is active;
- the lane control state is complete.

Reset must restore:

- PC to 0;
- completed request masks to 0;
- pending memory lane to 0;
- barrier PC hold cleared;
- memory reset cancellation contract honored by clearing processor memory state;
- register files to 0;
- memory request valid to 0.

A reset during memory or barrier operation cancels pending state. Responses that arrive after reset are ignored.

## 11. Area and Timing Priorities

No synthesis claim is made in Phase 1. The architectural ordering for later minimization is:

1. register file organization;
2. ALU sharing or lane reduction;
3. memory port width and implementation style;
4. mux and writeback width;
5. control state encoding;
6. barrier storage.

The first implementation should prioritize correctness and modular RTL. Area minimization should be based on laboratory synthesis data, not assumed PDK values.

## 12. Requirements for the Next Phase

Before Phase 2 begins:

- resolve whether 32 or 16 registers will be architectural;
- freeze the 32-bit instruction encodings;
- define standard RISC-V-style versus custom custom fields;
- define ADDI semantics if retained;
- define word alignment and memory error behavior;
- define the arbiter fairness and response protocol;
- define barrier reset and completion response behavior.
