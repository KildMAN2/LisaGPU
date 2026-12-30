# LISA Instruction Set Architecture

## 1. Architectural State

- 32-bit registers `x0` through `x31`, with one private file per lane
- `x0` is hardwired to zero
- 32-bit PC and instruction words
- shared PC and one shared instruction interface
- 4 lockstep lanes and threads
- 32-bit byte-addressed shared data memory
- arithmetic wraps modulo $2^{32}$

Lane `i` is thread `i`. Thread IDs are lane constants `0`, `1`, `2`, and `3`.

## 2. Instruction Summary

| Instruction | Format | Encoding key | Semantics |
|---|---|---|---|
| ADD rd,rs1,rs2 | R | `0x33, f3=0, f7=0` | lane_rd = lane_rs1 + lane_rs2 |
| SUB rd,rs1,rs2 | R | `0x33, f3=0, f7=0x20` | lane_rd = lane_rs1 - lane_rs2 |
| AND rd,rs1,rs2 | R | `0x33, f3=7, f7=0` | bitwise AND |
| OR rd,rs1,rs2 | R | `0x33, f3=6, f7=0` | bitwise OR |
| XOR rd,rs1,rs2 | R | `0x33, f3=4, f7=0` | bitwise XOR |
| ADDI rd,rs1,imm12 | I | `0x13, f3=0` | lane_rd = lane_rs1 + sign_extend(imm12) |
| LOAD rd,imm12(rs1) | I | `0x03, f3=2` | lane_rd = memory[lane_rs1 + sign_extend(imm12)] |
| STORE rs2,imm12(rs1) | S | `0x23, f3=2` | memory[lane_rs1 + sign_extend(imm12)] = lane_rs2 |
| TID rd | custom R | `0x0b, f3=0` | lane_rd = lane ID |
| BAR | custom R | `0x0b, f3=1` | wait for prior memory and lane arrivals |
| HALT | custom R | `0x2b, f3=0` | stop PC and instruction fetch until reset |
| NOP | pseudo-I | `ADDI x0,x0,0` | no architectural effect |
| MOV rd,rs | pseudo-R | `ADD rd,rs,x0` | lane_rd = lane_rs |

## 3. Required Instruction Details

### ADD

R-type. Opcode `0x33`, funct3 `0`, funct7 `0`. Adds lane-private 32-bit registers and writes the result. Wraps modulo $2^{32}$.

### SUB

R-type. Opcode `0x33`, funct3 `0`, funct7 `0x20`. Subtracts lane-private 32-bit registers and wraps modulo $2^{32}$.

### AND, OR, XOR

R-type. Opcode `0x33`. funct3 is `7`, `6`, or `4`, respectively. funct7 is `0`.

### ADDI

I-type. Opcode `0x13`, funct3 `0`. The 12-bit immediate is sign-extended. ADDI is standard RV32I encoding and is required for small constants and address construction.

### LOAD

I-type. Opcode `0x03`, funct3 `2`. Effective address is lane-private `rs1 + sign_extend(imm12)`. The request is serialized through the arbiter. PC advance waits for all required lane responses.

### STORE

S-type. Opcode `0x23`, funct3 `2`. Effective address is lane-private `rs1 + sign_extend(imm12)`. Each lane request is serialized. An accepted store is never reissued.

### TID

Custom R-type. Opcode `0x0b`, funct3 `0`, rs1=`0`, rs2=`0`, funct7=`0`. It writes the lane constant to `rd`. `TID x1` is `0x0000008B`.

### BAR

Custom R-type. Opcode `0x0b`, funct3 `1`, rs1=`0`, rs2=`0`, rd=`0`, funct7=`0`. Canonical word `0x0000100B`. In lockstep operation, all lanes arrive because they share the PC and execute the same instruction. BAR needs only a PC hold until prior memory operations are complete; no arrival register or dedicated controller is required.

### HALT

Custom R-type. Opcode `0x2b`, funct3 `0`, all fields zero. Canonical word `0x0000002B`. It latches halt until reset and prevents PC and instruction-fetch progress.

## 4. Pseudo-Instructions

NOP is `ADDI x0,x0,0`, canonical `0x00000013`. MOV is `ADD rd,rs,x0`; it uses no extra opcode or hardware.

LUI is omitted. It has no standard RV32 encoding in the required initial programs and would add an upper-immediate format and 32-bit constant-construction datapath. It may be reconsidered in a future compatibility stage.

## 5. Reserved Future Instructions

| Mnemonic | RV32 layout | Opcode | funct3 | Initial behavior |
|---|---|---:|---:|---|
| BEQ rs1,rs2,offset | B-type | `0x63` | `0` | illegal until Phase 9 |
| BNE rs1,rs2,offset | B-type | `0x63` | `1` | illegal until Phase 9 |
| JUMP offset | J/JAL alias | `0x6f` | none | illegal until Phase 9 |

Future JUMP is encoded as `JAL x0, offset`. Branch offsets are signed PC-relative byte offsets. Divergence requires active-lane masks or reconvergence state; it is not inferred from a shared PC alone.

## 6. Illegal Instructions

Unsupported opcode/funct combinations set `IllegalInstruction`, suppress register and memory effects, stall PC advancement, and require reset or a future trap mechanism.

Misaligned LOAD/STORE is also architectural error state. It is not silently split into byte accesses.
