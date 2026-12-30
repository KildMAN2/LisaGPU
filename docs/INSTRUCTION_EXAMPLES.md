# LISA Instruction Examples

## 1. Thread ID and Arithmetic

### Assembly

```asm
TID   x1
ADD   x2, x1, x1
ADD   x3, x2, x2
HALT
```

### Machine Code

| Address | Instruction | Hex |
|---:|---|---|
| 0x000 | `TID x1` | `0x0000008B` |
| 0x004 | `ADD x2,x1,x1` | `0x00108133` |
| 0x008 | `ADD x3,x2,x2` | `0x002101B3` |
| 0x00C | `HALT` | `0x0000002B` |

### Initial and Final State

| Lane | Initial x1/x2/x3 | Final x1 | Final x2 | Final x3 |
|---:|---|---:|---:|---:|
| 0 | 0/0/0 | 0 | 0 | 0 |
| 1 | 0/0/0 | 1 | 2 | 4 |
| 2 | 0/0/0 | 2 | 4 | 8 |
| 3 | 0/0/0 | 3 | 6 | 12 |

TID writes the lane index to x1. The next ADD doubles lane-private x1, and the final ADD doubles x2.

## 2. Parallel Vector Addition

### Assembly

```asm
LOAD  x1, 0(x5)
LOAD  x2, 0(x6)
ADD   x3, x1, x2
STORE x3, 0(x7)
BAR
HALT
```

### Machine Code

| Address | Instruction | Hex |
|---:|---|---|
| 0x000 | `LOAD x1,0(x5)` | `0x0002A083` |
| 0x004 | `LOAD x2,0(x6)` | `0x00032103` |
| 0x008 | `ADD x3,x1,x2` | `0x002081B3` |
| 0x00C | `STORE x3,0(x7)` | `0x0033A023` |
| 0x010 | `BAR` | `0x0000100B` |
| 0x014 | `HALT` | `0x0000002B` |

### Initial State

| Lane | x5 | x6 | x7 |
|---:|---:|---:|---:|
| 0 | 0x100 | 0x200 | 0x300 |
| 1 | 0x104 | 0x204 | 0x304 |
| 2 | 0x108 | 0x208 | 0x308 |
| 3 | 0x10C | 0x20C | 0x30C |

Initial memory:

| Address | A value | Address | B value |
|---:|---:|---:|---:|
| 0x100 | 10 | 0x200 | 100 |
| 0x104 | 20 | 0x204 | 200 |
| 0x108 | 30 | 0x208 | 300 |
| 0x10C | 40 | 0x20C | 400 |

### Final Memory

| Address | C value |
|---:|---:|
| 0x300 | 110 |
| 0x304 | 220 |
| 0x308 | 330 |
| 0x30C | 440 |

The first LOAD waits for four lane responses. The second LOAD waits for another four. ADD executes once as shared decode with four private ALU results. STORE waits for four serialized writes. BAR waits for STORE completion and all lane arrivals.

## 3. Self-Contained Parallel Vector Addition

This version initializes every lane address from reset using only TID, ADDI, and ADD.

### Assembly

```asm
TID   x1
ADDI  x5, x0, 256
ADDI  x6, x0, 512
ADDI  x7, x0, 768
ADD   x2, x1, x1
ADD   x2, x2, x2
ADD   x5, x5, x2
ADD   x6, x6, x2
ADD   x7, x7, x2
LOAD  x1, 0(x5)
LOAD  x2, 0(x6)
ADD   x3, x1, x2
STORE x3, 0(x7)
BAR
HALT
```

### Machine Code

| Address | Instruction | 32-bit binary | Hex |
|---:|---|---|---|
| 0x000 | `TID x1` | `0000000 00000 00000 000 00001 0001011` | `0x0000008B` |
| 0x004 | `ADDI x5,x0,256` | `000100000000 00000 000 00101 0010011` | `0x10000293` |
| 0x008 | `ADDI x6,x0,512` | `001000000000 00000 000 00110 0010011` | `0x20000313` |
| 0x00C | `ADDI x7,x0,768` | `001100000000 00000 000 00111 0010011` | `0x30000393` |
| 0x010 | `ADD x2,x1,x1` | `0000000 00001 00001 000 00010 0110011` | `0x00108133` |
| 0x014 | `ADD x2,x2,x2` | `0000000 00010 00010 000 00010 0110011` | `0x00210133` |
| 0x018 | `ADD x5,x5,x2` | `0000000 00010 00101 000 00101 0110011` | `0x002282B3` |
| 0x01C | `ADD x6,x6,x2` | `0000000 00010 00110 000 00110 0110011` | `0x00230333` |
| 0x020 | `ADD x7,x7,x2` | `0000000 00010 00111 000 00111 0110011` | `0x002383B3` |
| 0x024 | `LOAD x1,0(x5)` | `000000000000 00101 010 00001 0000011` | `0x0002A083` |
| 0x028 | `LOAD x2,0(x6)` | `000000000000 00110 010 00010 0000011` | `0x00032103` |
| 0x02C | `ADD x3,x1,x2` | `0000000 00010 00001 000 00011 0110011` | `0x002081B3` |
| 0x030 | `STORE x3,0(x7)` | `0000000 00011 00111 010 00000 0100011` | `0x0033A023` |
| 0x034 | `BAR` | `0000000 00000 00000 001 00000 0001011` | `0x0000100B` |
| 0x038 | `HALT` | `0000000 00000 00000 000 00000 0101011` | `0x0000002B` |

### Initial Data Memory

| Address | A value | Address | B value |
|---:|---:|---:|---:|
| 0x100 | 10 | 0x200 | 100 |
| 0x104 | 20 | 0x204 | 200 |
| 0x108 | 30 | 0x208 | 300 |
| 0x10C | 40 | 0x20C | 400 |

### Address and Result Execution

| Lane | x1=TID | x2 lane offset | x5 | x6 | x7 | C result |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0x100 | 0x200 | 0x300 | 110 |
| 1 | 1 | 4 | 0x104 | 0x204 | 0x304 | 220 |
| 2 | 2 | 8 | 0x108 | 0x208 | 0x308 | 330 |
| 3 | 3 | 12 | 0x10C | 0x20C | 0x30C | 440 |

The address offset is calculated as `TID + TID` followed by `x2 + x2`, so lane i gets `4*i`. It is not externally initialized.

## 4. Shared Memory and Barrier Synchronization

### Assembly

```asm
TID   x1
ADD   x2, x1, x1
ADD   x3, x2, x2
STORE x1, 64(x3)
BAR
LOAD  x4, 64(x3)
HALT
```

### Machine Code

| Address | Instruction | Hex |
|---:|---|---|
| 0x000 | `TID x1` | `0x0000008B` |
| 0x004 | `ADD x2,x1,x1` | `0x00108133` |
| 0x008 | `ADD x3,x2,x2` | `0x002101B3` |
| 0x00C | `STORE x1,64(x3)` | `0x0411A023` |
| 0x010 | `BAR` | `0x0000100B` |
| 0x014 | `LOAD x4,64(x3)` | `0x0401A203` |
| 0x018 | `HALT` | `0x0000002B` |

### Lane Execution

| Lane | TID x1 | x2 | x3 | Address | Stored/loaded value |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 64 | 0 |
| 1 | 1 | 2 | 4 | 68 | 1 |
| 2 | 2 | 4 | 8 | 72 | 2 |
| 3 | 3 | 6 | 12 | 76 | 3 |

Before STORE, memory locations 64–76 contain zero. After STORE:

| Address | Final value |
|---:|---:|
| 64 | 0 |
| 68 | 1 |
| 72 | 2 |
| 76 | 3 |

After LOAD:

| Lane | x4 |
|---:|---:|
| 0 | 0 |
| 1 | 1 |
| 2 | 2 |
| 3 | 3 |

## 4. Programmatic Verification

Run:

```powershell
& 'C:\Program Files\Keysight\ADS2026_Update2\tools\python\python.exe' scripts\verify_lisa_isa.py
```

The verifier constructs fields independently and compares representative and example words. It does not claim RTL simulation or synthesis results.
