# LISA - Minimal SIMT GPU Core

LISA is an academic SystemVerilog project for studying a minimal 32-bit SIMT processor. The initial design uses 4 threads and 4 execution lanes, one shared PC, private per-thread register files, shared instruction and data memory interfaces, and a serialized memory arbiter.

## Project Status

**Current phase:** Steps 3–4 — [Assembly demo and architecture comparison](docs/ASSEMBLY.md)

[Three-stage pipeline](diagrams/phase3/13-Pipeline.svg)

[Explore the four lanes and instruction traces](diagrams/phase3/README.md)

![LISA datapath](diagrams/phase3/00-Datapath.svg)

Run from the repository root with Python 3.10 or newer.

```sh
python3 scripts/verify_lisa_isa.py
python3 model/check.py
python3 model/run.py programs/vector_add.asm --trace --hex vector.hex
python3 model/compare.py
python3 model/check_assembly.py
```

[Simulation assumptions and results](model/README.md) · [Cycle traces](docs/VIRTUAL_SIMULATION.md)

Lab validation, RTL, synthesis and physical design remain pending.

## Initial Directory Structure

```text
LisaGPU/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── PROJECT_REQUIREMENTS.md
│   ├── DESIGN_DECISIONS.md
│   ├── REFERENCES.md
│   ├── ISA.md
│   ├── INSTRUCTION_ENCODING.md
│   ├── CONTROL_SIGNALS.md
│   ├── MEMORY_SEMANTICS.md
│   ├── INSTRUCTION_EXAMPLES.md
│   └── VIRTUAL_SIMULATION.md
├── rtl/                 # Reserved for Phase 6
├── tb/                  # Reserved for verification
├── model/               # Executable Python reference and checks
├── scripts/             # Reserved for simulation/synthesis scripts
├── diagrams/            # Reserved for editable architecture diagrams
├── presentations/       # Reserved for project presentations
└── results/             # Reserved for actual simulation and synthesis reports
```

## Phase 1 Deliverables

- `docs/ARCHITECTURE.md` - baseline architecture and critical evaluation
- `docs/PROJECT_REQUIREMENTS.md` - functional, RTL, verification, and laboratory requirements
- `docs/DESIGN_DECISIONS.md` - alternatives and engineering tradeoffs
- `docs/REFERENCES.md` - standards, research, and open-source references

## Phase 2 Deliverables

- `docs/ISA.md` - required and supporting instructions
- `docs/INSTRUCTION_ENCODING.md` - exact bit layouts and representative encodings
- `docs/CONTROL_SIGNALS.md` - decoder and FSM control ownership
- `docs/MEMORY_SEMANTICS.md` - byte addressing, handshake, stalls, barriers, and reset
- `docs/INSTRUCTION_EXAMPLES.md` - TID, vector, and shared-memory programs
- `scripts/verify_lisa_isa.py` - independent encoding and collision validation
- `docs/VIRTUAL_SIMULATION.md` - explicit cycle traces for instructions and memory/fault/reset cases

Amnon's primary project requirements and the implementation traceability table are maintained in `docs/PROJECT_REQUIREMENTS.md`.

## Baseline Architecture

- 32-bit data and instructions
- 4 threads and 4 execution lanes
- 32 registers per thread
- one shared PC
- one shared instruction memory interface
- private register file and ALU per lane
- one shared 32-bit data memory
- serialized memory arbitration
- explicit BAR synchronization
- no pipeline
- no divergence support in the initial implementation

## Development Sequence

1. Architecture research and design decisions - complete
2. ISA specification and instruction encoding - complete
3. Detailed processor schematics
4. Manual and Python reference simulation
5. Laboratory tool validation
6. Individual RTL modules
7. Processor integration
8. Functional verification
9. Branch and jump support
10. Synthesis and timing analysis
11. Preliminary physical layout
12. Final documentation and presentations

## Source and Measurement Policy

Architecture sources are documented in `docs/REFERENCES.md`. The project will not report technology areas, timing, power, or layout utilization until the corresponding laboratory tool and PDK information are actually known and executed.

