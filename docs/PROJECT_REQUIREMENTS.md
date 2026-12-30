# LISA Project Requirements

## 1. Project Scope

LISA shall be a minimal 32-bit SIMT processor implemented in synthesizable SystemVerilog for an academic VLSI project.

The Phase 1 deliverable is architecture and design research. It does not include RTL implementation.

## 2. Functional Requirements

FR-01: The processor shall execute a 32-bit instruction stream from a shared Program Counter.

FR-02: The initial processor shall support 4 threads and 4 execution lanes.

FR-03: The initial lane and thread counts shall be parameterizable in RTL, subject to architectural validation.

FR-04: Each thread shall have a private register file and a private set of ALU operands and results.

FR-05: The register file size shall be parameterizable. The Phase 1 baseline is 32 registers per thread.

FR-06: Register 0, if implemented as architectural register zero, shall always read as zero.

FR-07: The processor shall support ADD, SUB, AND, OR, XOR, LOAD, STORE, TID, and BAR.

FR-08: ADDI shall be considered a required Phase 2 encoding candidate unless the project explicitly adopts an alternative constant-generation convention.

FR-09: MOV and NOP shall not require separate hardware instructions in the initial implementation.

FR-10: BEQ, BNE, and JUMP shall be deferred until the branch implementation stage.

FR-11: The processor shall provide one shared instruction memory interface and one shared data memory interface.

FR-12: The data memory interface shall support aligned 32-bit word load and store operations.

FR-13: A load or store shall complete for every participating lane before the PC advances.

FR-14: A STORE transaction accepted by memory shall not be written again by the arbiter.

FR-15: BAR shall wait for all participating lane arrivals and all prior memory operations.

FR-16: Reset shall cancel pending memory and barrier state deterministically.

FR-17: Invalid instructions shall produce deterministic behavior. A fault or halt policy must be defined before RTL.

## 3. Architecture Requirements

AR-01: The initial processor shall have no pipeline.

AR-02: The initial processor shall use one shared PC.

AR-03: The initial processor shall execute arithmetic instructions without independent per-thread PCs.

AR-04: The initial processor shall use a single-port shared data memory.

AR-05: The memory arbiter shall serialize lane requests.

AR-06: The arbiter shall expose request, ready, response, and selected-lane state for verification.

AR-07: The barrier implementation shall use only the small amount of state required for lockstep operation.

AR-08: Branch divergence is out of scope for the initial implementation and shall require an explicit architecture change.

## 4. RTL Requirements

RR-01: Synthesizable RTL shall use explicit SystemVerilog widths and no simulation-only constructs.

RR-02: Sequential state shall use `always_ff`.

RR-03: Combinational state shall use `always_comb`.

RR-04: RTL shall avoid unintended latches and multiple drivers.

RR-05: RTL shall avoid combinational loops.

RR-06: Reset behavior shall be synchronous or asynchronous only as explicitly documented.

RR-07: RTL modules shall have documented interfaces and parameter defaults.

RR-08: The project shall not claim synthesis or timing data until an actual tool flow is executed.

## 5. Verification Requirements

VR-01: Unit tests shall cover arithmetic, register, memory, arbitration, barrier, and PC modules.

VR-02: Integration tests shall cover every supported instruction.

VR-03: Tests shall verify register-file independence between threads.

VR-04: Tests shall verify TID values 0 through 3.

VR-05: Tests shall verify memory stalls and delayed responses.

VR-06: Tests shall verify reset during memory and barrier states.

VR-07: Tests shall verify back-to-back memory instructions.

VR-08: Tests shall verify STORE is written once per accepted transaction.

VR-09: Tests shall verify same-address and different-address memory requests.

VR-10: A Python reference model shall compare architectural state with RTL simulation state.

VR-11: Assertions shall cover PC stall, memory completion, and barrier release invariants.

VR-12: The verification environment shall use self-checking tests wherever practical.

## 6. Documentation Requirements

DR-01: Architecture decisions shall record alternatives and assumptions.

DR-02: Research claims shall cite primary sources or original project documentation.

DR-03: Synthesis documents shall record actual tool, library, PDK, clock, and reported metrics.

DR-04: The project shall distinguish theoretical estimates from measured results.

DR-05: Documentation shall remain synchronized with RTL and testbench names.

## 7. Laboratory Requirements

LR-01: The project shall remain compatible with the laboratory toolchain actually available in the Technion environment.

LR-02: No PDK path, clock constraint, clock frequency, area, power, or utilization value is assumed before laboratory configuration is known.

LR-03: A small synthesis-compatible counter is to be used to validate tools after RTL setup.

LR-04: Preliminary physical design shall follow the laboratory flow only after functional simulation and synthesis are established.

## 8. Out of Scope for Phase 1

- SystemVerilog RTL;
- branch divergence hardware;
- caches;
- virtual memory;
- floating-point arithmetic;
- 64-bit execution;
- SIMD packed arithmetic;
- warp scheduling across more than one program;
- texture units;
- tensor units;
- atomics;
- device-host runtime software;
- compiler implementation;
- claims of measured area, frequency, or power.
