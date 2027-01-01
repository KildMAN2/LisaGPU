# LISA Project Requirements

## 1. Project Scope

LISA shall be a minimal 32-bit SIMT processor implemented in synthesizable SystemVerilog for an academic VLSI project.

The Phase 1 deliverable is architecture and design research. Phase 2 defines the ISA and encoding specification. Neither phase includes RTL implementation.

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

## 8. Supervisor Requirements from Amnon

The following requirements are the primary project scope. They do not imply implementation in Phase 2.

| ID | Original requirement |
|---|---|
| AM-01 | Give a name to the processor. |
| AM-02 | Decide which commands to support. |
| AM-03 | Basic arithmetic: ADD, SUB, AND, OR, XOR. |
| AM-04 | Memory: LOAD and STORE. |
| AM-05 | Later: Branch and Jump. |
| AM-06 | SIMT synchronization: BAR. |
| AM-07 | Each thread has its own thread ID. |
| AM-08 | Build a schematic similar to a RISC-V datapath. |
| AM-09 | Perform a virtual simulation on the schematic. |
| AM-10 | Run a simple simulation in the VLSI laboratory. |
| AM-11 | Implement the design in SystemVerilog. |
| AM-12 | Run final processor simulations. |
| AM-13 | Optionally compare against RISC-V. |
| AM-14 | Perform synthesis and preliminary layout. |
| AM-15 | Prepare presentations and the project book. |

## 9. Requirements Traceability

Status meanings:

- `Documented`: the requirement has been specified but implementation is not started.
- `Partially specified`: the architectural role is defined, but implementation and verification remain future work.
- `Planned`: the requirement is reserved for a later approved phase.
- `Future verification`: no RTL or laboratory result exists and must not be reported until executed.

| ID | Requirement | Corresponding document | Intended implementation module | Verification method | Status |
|---|---|---|---|---|---|
| AM-01 | Processor name | `README.md`, `docs/ARCHITECTURE.md` | Project/module namespace | Repository and RTL naming review | Documented |
| AM-02 | Select commands | `docs/ISA.md`, `docs/INSTRUCTION_ENCODING.md` | `instruction_decoder`, `control_unit` | Encoding collision script and decoder tests | Partially specified |
| AM-03 | Arithmetic | `docs/ISA.md`, `docs/CONTROL_SIGNALS.md` | `alu`, `alu_control`, four `execution_lane` modules | Instruction-directed and randomized arithmetic tests | Documented |
| AM-04 | Memory | `docs/ISA.md`, `docs/MEMORY_SEMANTICS.md` | `memory_arbiter`, shared data memory | Stall, handshake, load routing, store-repeat tests | Documented |
| AM-05 | Branch and Jump | `docs/ISA.md`, `docs/INSTRUCTION_ENCODING.md` | `branch_unit`, future PC multiplexer | Reserved encoding and future branch/jump tests | Planned |
| AM-06 | BAR | `docs/MEMORY_SEMANTICS.md`, `docs/CONTROL_SIGNALS.md` | `barrier_controller` or FSM-owned state | Arrival-mask and memory-completion assertions | Documented |
| AM-07 | Thread IDs | `docs/ARCHITECTURE.md`, `docs/ISA.md` | `thread_id`, TID writeback selector | TID x1 directed test across lanes 0-3 | Documented |
| AM-08 | RISC-V-style schematic | `diagrams/phase3/00-Datapath.svg`, `diagrams/phase3/README.md` | Full datapath integration | Schematic-to-RTL comparison | Schematics drawn, RTL comparison pending |
| AM-09 | Virtual simulation | `model/lisa.py`, `model/check.py`, `docs/VIRTUAL_SIMULATION.md` | Python model and RTL simulator | Hand traces vs Python, then Python vs RTL | Python checks passed, RTL pending |
| AM-10 | Laboratory simple simulation | `docs/VERIFICATION_PLAN.md`, `docs/RESULTS.md` future | Counter test first, then processor testbench | Executed laboratory logs and waveforms | Future verification |
| AM-11 | SystemVerilog implementation | RTL modules under `rtl/` | All Phase 6 modules | Compile, lint, unit, and integration tests | Planned |
| AM-12 | Final processor simulation | `tb/`, `docs/VERIFICATION_PLAN.md` future | Integrated `lisa_top` | Full self-checking processor tests | Future verification |
| AM-13 | RISC-V comparison | `docs/RESULTS.md` future | Optional benchmark harness | Equivalent workload performance/area comparison | Optional; no result yet |
| AM-14 | Synthesis and layout | `docs/SYNTHESIS.md`, `docs/PHYSICAL_DESIGN.md` future | Laboratory synthesis and P&R flow | Actual reports and layout checks | Future verification |
| AM-15 | Presentations and project book | `presentations/`, project documentation | Editorial and diagram artifacts | Mid/final review and export checks | Planned |

## 10. Phase 2 Minimum ISA Scope

The initial Phase 2 ISA includes ADD, SUB, AND, OR, XOR, LOAD, STORE, TID, and BAR.

ADDI is retained as a minimal supporting instruction because it initializes small constants and constructs memory offsets without a separate LUI-like path.

HALT is retained for controlled simulation termination. It is a small architectural state, not a general host/system instruction.

MOV is implemented only as `ADD rd,rs,x0`. NOP is implemented only as `ADDI x0,x0,0`. LUI is omitted until the project has a demonstrated requirement.

BEQ, BNE, and JUMP are reserved encodings and are not active in the initial implementation.

## 11. Out of Scope for Phase 1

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
