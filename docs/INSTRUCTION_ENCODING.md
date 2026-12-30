# LISA Instruction Encoding

## 1. Encoding Convention

LISA uses 32-bit little-endian instruction words in memory. Bit numbering is MSB 31 through LSB 0.

Standard RV32 layouts are used for arithmetic, immediate, load, store, branch, and jump instructions. Two custom opcode values are reserved for LISA-specific instructions:

- `0x0b`: custom-0, TID and BAR
- `0x2b`: custom-1, HALT

## 2. R-type Format

```text
31              25 24     20 19     15 14  12 11  7 6       0
+----------------+--------+--------+------+-----+--------+
| funct7[6:0]    | rs2    | rs1    | f3   | rd  | opcode |
+----------------+--------+--------+------+-----+--------+
 7 bits            5 bits   5 bits   3     5     7
```

```text
31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0
|<------- funct7 ------->|<-- rs2 -->|<-- rs1 -->|<- f3 ->|<- rd ->|<---- opcode ---->|
```

| Instruction | opcode | funct3 | funct7 |
|---|---:|---:|---:|
| ADD | `0x33` | `0x0` | `0x00` |
| SUB | `0x33` | `0x0` | `0x20` |
| AND | `0x33` | `0x7` | `0x00` |
| OR | `0x33` | `0x6` | `0x00` |
| XOR | `0x33` | `0x4` | `0x00` |

Example `ADD x3, x1, x2`:

```text
funct7=0000000
rs2=x2=00010
rs1=x1=00001
funct3=000
rd=x3=00011
opcode=0110011

0x002081B3
```

## 3. I-type Format

```text
31                           20 19     15 14  12 11  7 6       0
+-----------------------------+--------+------+-----+--------+
| imm[11:0]                   | rs1    | f3   | rd  | opcode |
+-----------------------------+--------+------+-----+--------+
 12 bits                       5 bits   3     5     7
```

| Instruction | opcode | funct3 |
|---|---:|---:|
| ADDI | `0x13` | `0x0` |
| LOAD | `0x03` | `0x2` |

The immediate is sign-extended to 32 bits.

Example `ADDI x2, x1, -2`, using 12-bit two's-complement immediate `0xFFE`:

```text
0xFFE08113
```

Example `LW`-style `LOAD x6, 16(x5)`:

```text
imm=000000010000
rs1=x5=00101
funct3=010
rd=x6=00110
opcode=0000011

0x0102A303
```

## 4. S-type Format

```text
31       25 24     20 19     15 14  12 11       7 6       0
+-----------+--------+--------+------+----------+--------+
| imm[11:5] | rs2    | rs1    | f3   | imm[4:0] | opcode |
+-----------+--------+--------+------+----------+--------+
 7 bits       5 bits   5 bits   3     5 bits     7
```

Example `STORE x7, 16(x5)`:

```text
imm[11:5]=0000000
rs2=x7=00111
rs1=x5=00101
funct3=010
imm[4:0]=10000
opcode=0100011

0x0072A823
```

## 5. B-type Format

```text
31 30             25 24     20 19     15 14  12 11       8 7 6       0
+--+----------------+--------+--------+------+----------+--+--------+
|12| imm[10:5]      | rs2    | rs1    | f3   | imm[4:1] |11| opcode |
+--+----------------+--------+--------+------+----------+--+--------+
 1     6 bits          5 bits   5 bits   3      4 bits    1   7
```

The full signed offset is:

```text
[imm12, imm10:5, imm4:1, imm11]
```

It is sign-extended and PC-relative. BEQ and BNE offsets must be even; bit 0 is implicitly zero.

| Instruction | opcode | funct3 |
|---|---:|---:|
| BEQ | `0x63` | `0x0` |
| BNE | `0x63` | `0x1` |

Example BEQ `BEQ x1,x2,+8`: `0x00208463`.

Example BNE `BNE x1,x2,-8`: `0xFE209CE3`.

## 6. J-type Format

```text
31 30              21 20 19        12 11  7 6       0
+--+-----------------+--+-----------+-----+--------+
|20| imm[10:1]       |11| imm[19:12]| rd  | opcode |
+--+-----------------+--+-----------+-----+--------+
 1      10 bits        1     8 bits    5     7
```

The signed PC-relative offset is reconstructed as:

```text
[imm20, imm10:1, imm11, imm19:12, 0]
```

LISA JUMP is defined as `JAL x0, offset`, canonical opcode `0x6f`, with `rd = x0`.

Example `JUMP +16`: `0x0100006F`.

## 7. Custom TID/BAR Format

TID and BAR use R-type layout with custom opcode `0x0b`.

```text
31:25 funct7  24:20 rs2  19:15 rs1  14:12 funct3  11:7 rd  6:0 opcode
0000000       00000     00000     000/001     rd/0   0001011
```

| Instruction | opcode | funct3 | rs1 | rs2 | rd |
|---|---:|---:|---:|---:|---:|
| TID | `0x0b` | `0x0` | `0` | `0` | destination |
| BAR | `0x0b` | `0x1` | `0` | `0` | `0` |

Example `TID x1`: `0x0000008B`.

Example `BAR`: `0x0000100B`.

## 8. Custom HALT Format

HALT uses R-type layout with custom opcode `0x2b`:

```text
31:25 0000000  24:20 00000  19:15 00000  14:12 000  11:7 00000  6:0 0101011
```

Canonical encoding: `0x0000002B`.

## 9. Complete Representative Hex Table

| Instruction and fields | Binary | Hex |
|---|---|---|
| ADD x3,x1,x2 | `0000000 00010 00001 000 00011 0110011` | `0x002081B3` |
| SUB x3,x1,x2 | `0100000 00010 00001 000 00011 0110011` | `0x402081B3` |
| AND x3,x1,x2 | `0000000 00010 00001 111 00011 0110011` | `0x0020F1B3` |
| OR x3,x1,x2 | `0000000 00010 00001 110 00011 0110011` | `0x0020E1B3` |
| XOR x3,x1,x2 | `0000000 00010 00001 100 00011 0110011` | `0x0020C1B3` |
| ADDI x2,x1,-2 | `111111111110 00001 000 00010 0010011` | `0xFFE08113` |
| NOP | `000000000000 00000 000 00000 0010011` | `0x00000013` |
| MOV x2,x1 | `0000000 00000 00001 000 00010 0110011` | `0x00008133` |
| LOAD x6,16(x5) | `000000010000 00101 010 00110 0000011` | `0x0102A303` |
| STORE x7,16(x5) | `0000000 00111 00101 010 10000 0100011` | `0x0072A823` |
| TID x1 | `0000000 00000 00000 000 00001 0001011` | `0x0000008B` |
| BAR | `0000000 00000 00000 001 00000 0001011` | `0x0000100B` |
| HALT | `0000000 00000 00000 000 00000 0101011` | `0x0000002B` |
| BEQ x1,x2,+8 | `0 000000 00010 00001 000 0100 0 1100011` | `0x00208463` |
| BNE x1,x2,-8 | `1 111111 00010 00001 001 1100 1 1100011` | `0xFE209CE3` |
| JUMP +16 | `0 0000001000 0 00000000 00000 1101111` | `0x0100006F` |

## 10. Collision Policy

Concrete instruction keys are:

- R arithmetic: `(opcode 0x33, funct3, funct7)`
- I immediate/load: `(opcode 0x13/0x03, funct3)`
- S store: `(opcode 0x23, funct3)`
- Custom: `(opcode 0x0b/0x2b, funct3, funct7)`
- Branch: `(opcode 0x63, funct3)`
- Jump: `(opcode 0x6f)`

NOP and MOV are aliases and intentionally generate an existing encoding rather than a new opcode/key.
