# LISA Reference Sources

This list separates standards and primary technical sources from implementation examples and educational references.

## Primary Technical Sources

### RISC-V ISA

- RISC-V International. *The RISC-V Instruction Set Manual: Volume I, Unprivileged Architecture*. https://docs.riscv.org/reference/isa/
- Andrew Waterman, Yunsup Lee, David Patterson, and Krste Asanovic. *The RISC-V Instruction Set Manual, Volume I: Base User-Level ISA*. Technical Report UCB/EECS-2011-62, EECS Department, UC Berkeley, 2011. https://www2.eecs.berkeley.edu/Pubs/TechRpts/2011/EECS-2011-62.pdf
- Andrew Waterman and Krste Asanovic. *The RISC-V Instruction Set Manual, Volume I: Unprivileged ISA*. RISC-V International.

These sources establish base instruction formats, register naming, and architectural principles. LISA is custom and not claimed to be RV32I-compatible unless a Phase 2 encoding decision explicitly adopts an existing RISC-V instruction.

### Vortex Open-Source GPGPU

- Blaise Tine, Krishna Praveen Yalamarthy, Fares Elsabbagh, and Hyesoon Kim. *Vortex: Extending the RISC-V ISA for GPGPU and 3D-Graphics*. MICRO 2021. DOI: 10.1145/3466752.3480128. https://doi.org/10.1145/3466752.3480128
- Vortex project repository. https://github.com/vortexgpgpu/vortex
- Vortex project documentation and tutorials. https://github.com/vortexgpgpu/vortex_tutorials

Relevance:

- configurable cores, warps, threads, lanes, and functional units;
- RISC-V extension strategy;
- open-source RTL, simulation, and FPGA implementation context;
- evidence that a minimal GPU architecture grows substantially with scheduling and memory systems.

### NVIDIA Architecture and SIMT Context

- NVIDIA. *Tesla P100: NVIDIA Tesla P100 Accelerator.* Pascal architecture information. https://developer.nvidia.com/blog/inside-pascal/
- NVIDIA. Pascal GP100 architecture documentation and performance data.
- NVIDIA CUDA documentation. *CUDA C++ Programming Guide*, SIMT execution model and warp terminology. https://docs.nvidia.com/cuda/cuda-c-programming-guide/

Relevance:

- streaming multiprocessor organization;
- 32-thread warp concepts in CUDA documentation;
- register files and scheduler occupancy;
- lockstep execution and divergence concepts.

The Phase 1 LISA design is not a CUDA implementation and should not be described as binary-compatible with NVIDIA GPUs.

## Open-Source Educational GPU Examples

- Adam Maj. *tiny-gpu* educational GPU repository. https://github.com/adam-maj/tiny-gpu

Relevance:

- a small educational GPU implementation can demonstrate that thread, lane, memory, and control choices must be designed together;
- repository availability and exact architecture should be checked again before implementation because open-source projects change over time.

Before using source code or diagrams from a project, verify the repository license and document what is original versus derived.

## Datapath and HDL References

- David A. Patterson and John L. Hennessy. *Computer Organization and Design RISC-V Edition: The Hardware Software Interface*.
- John L. Hennessy and David A. Patterson. *Computer Architecture: A Quantitative Approach*.
- RISC-V International specifications and contributed technical documentation.

Relevance:

- PC+4 datapath;
- register file, ALU, decoder, and control unit organization;
- load/store timing;
- branch target behavior;
- memory hierarchy and area/performance tradeoffs.

## Research Topics for Later Phases

1. Divergent branch reconvergence and active thread masks.
2. Register file design for ASIC and FPGA.
3. Memory coalescing and collision behavior.
4. Barrier implementation in lockstep and scheduled architectures.
5. Workload-dependent utilization and lane occupancy.
6. Multi-cycle versus pipelined datapath tradeoffs.
7. Scalar RISC-V and SIMT core comparisons under identical workloads.

## Source-Use Rules

- Standards and architecture manuals are authoritative for defined instruction semantics.
- Open-source repositories are implementation examples, not architectural proof.
- Company whitepapers describe commercial implementations and should not be copied directly into LISA.
- No PDK, synthesis library, or physical result is cited without a laboratory artifact.
- Every later implementation claim must include a source file, test, log, or report.

## Reference Status

The sources above support the architecture concepts reviewed in Phase 1. They do not validate any LISA RTL because no RTL has been written.
