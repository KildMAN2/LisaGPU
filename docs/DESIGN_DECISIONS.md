# LISA Phase 1 Design Decisions

This document records alternatives, assumptions, and engineering tradeoffs. It is not a list of implemented features.

## DD-01: 4 or 8 Execution Lanes

### 4 lanes

**Advantages**

- Direct one-to-one lane/thread mapping for the baseline 4-thread group.
- Two independent 32-bit ALU operands per lane fit a simple datapath.
- Arithmetic and memory tests remain small.
- The register file and writeback area are easy to estimate.
- Register 32×32 storage is 4096 bits across 4 lanes, manageable in FPGA or ASIC study.

**Disadvantages**

- Lower parallel arithmetic throughput than 8 lanes.
- A wider thread count would require a second architecture stage.

**Hardware complexity:** 4 ALUs, 4 register banks, 4 lane memory interfaces before serialization.

### 8 lanes

**Advantages**

- 2× arithmetic throughput for uniform code.
- Better demonstration of thread scaling.

**Disadvantages**

- 2× ALUs and private register storage relative to the 4-lane baseline.
- Memory requests are longer to arbitrate.
- Register-read and writeback multiplexers become wider.
- More TID values and test combinations.
- The shared memory port becomes a larger bottleneck.

**Hardware complexity:** 8 ALUs, 8 register banks, up to 8 pending memory addresses.

### Recommendation

Use 4 lanes initially. An 8-lane design does not add enough architectural insight until memory arbitration and control are verified. Keep lane and thread parameters separate enough for later scaling.

**Engineering justification:** minimize the number of moving parts. The 4-lane implementation validates every data path that 8 lanes would validate, and the 8-lane version can be parameterized later if it remains practical.

---

## DD-02: 16-bit or 32-bit Data

### 16-bit

**Advantages**

- Smaller register files and ALUs.
- Lower memory and interconnect width.
- Faster data paths in some laboratory technologies.

**Disadvantages**

- Limited address space.
- Unnatural mismatch with standard RISC-V-style 32-bit instruction formats.
- More instruction encoding variants may be needed for 32-bit addresses.
- Hardware reuse and future compatibility are weaker.

**Hardware complexity:** 16-bit adders, registers, memories, and TID constants.

### 32-bit

**Advantages**

- Direct word addressing and 32-bit address values.
- Easier comparison with RV32I datapath concepts.
- Instruction and data widths can remain 32 bits.
- ALU wraparound and register zero semantics are straightforward.

**Disadvantages**

- Larger register files and ALUs.
- Wider memory interface and muxes.

**Hardware complexity:** four 32-bit ALUs, 32-bit PC, 32-bit memory bus, and 32-bit register storage.

### Recommendation

Use 32-bit data and addresses. It aligns with the project objective and RISC-V-style architectural learning, and it avoids a 16-bit address ISA that would prematurely increase encoding complexity.

**Engineering justification:** data width is not only storage width. It defines PC, address, register, immediate, and memory bus conventions. 32 bits gives one consistent architectural width.

---

## DD-03: 16 or 32 Registers per Thread

### 16 registers

**Advantages**

- 4×16×32 = 2048 bits of register storage, 50% of the 32-register baseline.
- Smaller 4-bit register address fields.
- Lower per-bank mux area.

**Disadvantages**

- Programmers may run out of registers quickly.
- Compiler and assembly compatibility diverges from standard x0-x31 naming.
- Register address truncation or aliasing can create confusing ISA behavior.

**Hardware complexity:** 16×32 storage per lane, 4-bit addresses.

### 32 registers

**Advantages**

- Matches the RV32 register name convention.
- Leaves x0 available as architectural zero.
- Provides a clean future extension path to RISC-V subsets.
- Supports small programs without register pressure.

**Disadvantages**

- 4×32×32 = 4096 bits of register storage.
- 5-bit register addresses and larger decoders.
- In synthesized flip-flop implementations, read muxes and write decoders can dominate small ALU area.

**Hardware complexity:** 32×32 storage per lane, 5-bit address fields, per-lane write decoders.

### Recommendation

Use 32 registers per thread with register zero. This is a provisional baseline, not a measured optimum. RTL parameters shall permit a 16-register study only after the primary datapath works.

**Engineering justification:** RV32-style 5-bit addressing improves education and future compatibility. The extra register area is modest relative to a complete core and should be removed only if synthesis demonstrates a real bottleneck.

---

## DD-04: Single-Cycle or Multi-Cycle Design

### Single-cycle arithmetic

**Advantages**

- Arithmetic instructions execute in one well-defined processor step.
- PC, decode, ALU, and register writeback are easier to trace.
- Fewer arithmetic control states.

**Disadvantages**

- Instruction memory, ALU, and register writeback must combine in one clock period.
- Memory operations cannot fit the same assumptions.
- The clock frequency is constrained by the longest path.

### Multi-cycle design

**Advantages**

- Separates instruction fetch, decode, execute, memory, and writeback phases.
- Allows slower memory and a lower clock frequency.
- Creates explicit state invariants.

**Disadvantages**

- More control FSM states.
- PC and stalled state require careful reset handling.
- More verification phases and debug visibility are needed.

### Recommendation

Use a multi-cycle processor at the system level with single-cycle arithmetic steps. LOAD and STORE are multi-cycle lane transactions, and BAR waits for completion. The instruction memory interface and data memory interface remain visibly separate.

**Engineering justification:** a processor that claims a one-clock memory request and then silently assumes a response would be incorrect for real RTL and synthesis. Multi-cycle memory plus immediate arithmetic is the simplest honest model.

---

## DD-05: Shared or Per-Thread PCs

### One shared PC

**Advantages**

- Lowest PC and instruction fetch cost.
- Lockstep fetch and decode are naturally synchronized.
- BAR requires no instruction-PC queue.
- Easy trace and verification.

**Disadvantages**

- No independent branch divergence.
- Thread-specific control flow requires later active-mask hardware.

**Hardware complexity:** one 32-bit PC, one instruction fetch address, one PC+4 adder, one next-PC mux.

### Per-thread PCs

**Advantages**

- Independent control flow.
- Closer to general MIMD behavior.

**Disadvantages**

- Four instruction PCs and instruction fetches or a schedule to coordinate them.
- Independent register and control state.
- A lockstep BAR becomes a thread scheduling problem.
- Much more area and verification complexity.

### Recommendation

Use one shared PC for all 4 lanes initially.

**Engineering justification:** a shared PC preserves the defining SIMT lockstep property and avoids introducing branch divergence before the first datapath is verified.

---

## DD-06: Memory Arbitration

### Fixed priority

**Advantages**

- Small hardware.
- Deterministic selected lane.
- Easy to trace.

**Disadvantages**

- Lane 0 can dominate repeated requests.
- It can delay high lanes in fairness-sensitive workloads.

### Round robin alternative

**Advantages**

- Fairer request selection.
- Avoids starvation under repeated requests.

**Disadvantages**

- Pointer and arbitration state are needed.
- State reset and wrap-around behavior require testing.

### Per-lane FIFO

**Advantages**

- Best request ordering isolation.

**Disadvantages**

- Four FIFOs and response routing are excessive for a first processor.

### Recommendation

Use fixed-priority arbitration with a 4-bit pending mask. Select lane 0, then lane 1, lane 2, and lane 3. Clear each lane when its single outstanding transaction completes. No lane selection pointer is needed.

**Engineering justification:** fixed priority is simpler and deterministic. Starvation cannot occur for a finite four-lane memory instruction while memory responds because lane 0, 1, 2, and 3 complete in that fixed order.

The arbiter shall serialize writes and loads. Same-address requests are legal but are not merged. A STORE to address `A` followed by a LOAD from `A` cannot begin until the STORE has completed and response state is observed.

---

## DD-07: Barrier Controller

### No dedicated controller

**Advantages**

- Lowest hardware cost.
- Shared PC means all lanes arrive together.

**Disadvantages**

- Memory-complete and arrival conditions can be scattered across control logic.
- Future masks require invasive changes.

### Per-group arrival mask/controller alternative

**Advantages**

- Explicit `arrival_mask`, release state, and reset state.
- Easy assertions.
- Small future extension path.

**Disadvantages**

- 4-bit mask and 2-3 FSM states are small added hardware.

### Counter and ticket system

**Advantages**

- Supports grouped threads and barriers.

**Disadvantages**

- Unnecessary for one lockstep group.
- Adds counters and per-thread state.

### Recommendation

Use no dedicated barrier controller or arrival register. BAR is a shared-PC instruction that holds PC advancement until all prior memory operations are complete.

Release rule:

```text
barrier_release = barrier_encountered && all_previous_memory_complete
```

**Engineering justification:** lockstep execution makes every lane encounter the same BAR at the same PC, so an arrival mask would duplicate already-proven synchronization. Independent thread groups can be added later by grouping threads and replacing this shared rule with a per-group arrival mask and release state.

---

## DD-08: Thread ID Implementation

### Stored at reset

**Advantages**

- TID is an ordinary per-lane register-like value.

**Disadvantages**

- Uses 4×32 bits of state unnecessarily.
- TID could be overwritten if exposed as an ordinary register.

### Combinational lane constant

**Advantages**

- No storage or reset state.
- TID cannot change during execution.
- Zero-cost wiring per lane.
- Parallel TID writes to the destination register are simple.

**Disadvantages**

- A TID instruction must replace register-source data with lane constants.

### Recommendation

Generate TID as a parameterized lane constant and write it to the architectural destination register on TID execution.

**Engineering justification:** TID is identity state, not general-purpose state. It should not consume register file storage or a new register-bank write source beyond the existing writeback mux.

---

## DD-09: Instruction Necessity

| Instruction | Necessity in initial ISA | Rationale |
|---|---|---|
| ADD/SUB/AND/OR/XOR | Required | Core arithmetic and logical operations |
| LOAD/STORE | Required | Shared memory and lane-independent addressing |
| TID | Required | Demonstrates thread-local behavior |
| BAR | Required | Explicit synchronization requirement |
| ADDI | Strongly recommended | Enables constants and easier address construction |
| MOV | Not required | Implement as ADD rd, rs1, x0 |
| NOP | Not required | Implement as ADD x0, x0, x0 |
| HALT | Verification extension | Useful but not architectural datapath state |
| LUI | Not required | Deferred until 32-bit constants are needed |

BEQ, BNE, and JUMP are Phase 9 additions and require PC-relative branch logic and a future divergence policy.

---

## DD-10: Future Branch Support

### Alternative A: shared branch outcome

Only one PC branch outcome is allowed. If all lanes agree, PC follows branch or fall-through. If lanes disagree, behavior is undefined or faults.

**Recommended initially only:** it preserves lockstep and avoids partial implementation.

### Alternative B: shared PC with lane predicates

A branch unit computes lane predicates and stores active-lane masks. The processor executes both regions under a reconvergence mechanism.

**Advantages:** basic SIMT divergence.

**Disadvantages:** reconvergence PC, active masks, stack state, and nested branch handling.

### Alternative C: per-thread PCs

**Advantages:** full independent control flow.

**Disadvantages:** instruction scheduling and caches become major architecture components.

### Recommendation

For Phase 9, implement shared PC branch outcomes if all lane comparisons agree. Document disagreement behavior. The future full solution should use a reconvergence stack and active-lane masks, not per-thread PCs, unless LISA becomes a scheduled multithreaded GPU core.

BEQ and BNE should compare lane register values. JUMP should update PC. A direct-branch PC target should be:

```text
next_pc = pc + sign_extended_offset
```

The exact offset scale is to be selected in Phase 2 and applied consistently in RTL and the reference model.

---

## DD-11: Synthesis Area Minimization

### First implementation priority

- parameterize lane, thread, and register count;
- avoid separate NOP/MOV/LUI instructions;
- use register zero instead of a dedicated MOV; 
- share decode and control between lanes;
- share one PC and one instruction memory interface;
- share one data memory and one arbiter;
- use no dedicated barrier state machine in initial lockstep operation;
- keep arithmetic as ADD/SUB plus AND/OR/XOR rather than complex ALUs;
- reset only necessary architectural state.

### Strongly avoid before measurements

- speculative partitioners or scheduling optimizations;
- caches without a measured workload need;
- per-thread instruction queues;
- four independent data memories;
- a per-lane barrier system;
- a FIFO arbiter for each lane;
- physical data-width changes without updating addressing.

### Measurement order

1. RTL compile and lint.
2. Functional simulation.
3. Counter synthesis.
4. Full-processor synthesis.
5. Area and cell count report.
6. Timing and critical-path report.
7. Register file implementation comparison.
8. Power estimate only if the technology flow supports it.

## DD-12: Hardware Resources That Will Dominate

| Resource | Initial expected significance | Why |
|---|---|---|
| Register files | High | 32×32 bits in each of 4 lanes |
| ALUs | High | Four 32-bit arithmetic/logic units |
| Writeback/mux logic | Medium | Lane-private writes and memory responses |
| Shared data memory | Potentially high | Depends on technology implementation |
| Decoder/control | Low-medium | One shared control path |
| Arbiter | Low-medium | Five or fewer control states plus masks |
| Barrier | Low | One 4-bit mask and small FSM |
| PC/control adders | Low | One PC+4 and future branch adder |

No area or transistor claim is made until synthesis uses an actual PDK or FPGA device.
