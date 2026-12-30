# LISA Memory and Execution Semantics

## 1. Address and Data Width

Addresses and registers are 32 bits.

- Address space: byte-addressed 32-bit offsets over a 32-bit address value
- Data memory word size: 32 bits
- Minimum addressable unit: 8 bits
- Instruction words: 32 bits
- Instruction address increment: 4 bytes
- LOAD/STORE data size: 32 bits

## 2. Endianness

LISA defines little-endian data memory for the initial implementation.

For word value `0x01234567` stored at address `A`:

| Address | Byte |
|---|---|
| A | `0x67` |
| A+1 | `0x45` |
| A+2 | `0x23` |
| A+3 | `0x01` |

Instruction memory uses the same 32-bit little-endian convention. Since an instruction is accessed as one 32-bit word, byte order is externally visible only to byte-inspection or debugger tools.

## 3. Effective Address

The effective address for lane `i` is:

```text
effective_address[i] = rs1_lane[i] + sign_extend(imm12)
```

For offsets, the 12-bit value is sign-extended exactly once. Arithmetic wraps modulo $2^{32}$.

No 16-bit address or packed 16-bit memory operation is provided.

## 4. Alignment

A word access is aligned only when:

```text
address[1:0] == 2'b00
```

Misaligned LOAD or STORE behavior:

- set `MisalignedMemoryAccess = 1`;
- inhibit memory write;
- prevent PC advance;
- enter an architectural illegal/misaligned state;
- expose PC and lane address for debug.

If the misalignment policy is later implemented as a trap, it will require a trap PC and trap state. No trap vector is specified in Phase 2.

The memory arbiter must not split a misaligned word access into bytes.

## 5. LOAD Semantics

For a LOAD in lane `i`:

```text
address[i] = rs1_lane[i] + sign_extend(offset)
response_data[i] = memory[address[i]]
rd_lane[i] = response_data[i]
```

The four lane addresses may differ. The baseline arbiter sends at most one request per cycle.

The LOAD instruction is blocked until:

- every required lane request is accepted;
- every required response is received;
- every lane's load value is routed to the correct lane;
- all load writebacks complete.

The PC does not advance from a LOAD until all four lane results are ready.

## 6. STORE Semantics

For a STORE in lane `i`:

```text
address[i] = rs1_lane[i] + sign_extend(offset)
memory[address[i]] = rs2_lane[i]
```

Each lane produces one write request. The arbiter processes them serially:

1. select an uncompleted lane;
2. present address and data;
3. wait for `request_ready`;
4. mark the request accepted;
5. remove it from the pending mask;
6. wait for response/acknowledgment;
7. mark the lane complete.

An accepted STORE is never reissued. If `request_ready` is asserted and `request_valid` is deasserted in a later cycle, the transaction must remain remembered as accepted.

Same-address stores are allowed. Their values are observed in arbitration order. The baseline round-robin or fixed-priority result must be deterministic and documented.

## 7. Memory Request and Response Handshake

The baseline logical interface is:

```text
request_valid         1-bit
request_ready         1-bit
mem_read              1-bit
mem_write             1-bit
lane_id               2-bit
address[31:0]         32-bit
write_data[31:0]      32-bit
response_valid        1-bit
response_lane[1:0]    2-bit
read_data[31:0]       32-bit
```

The request and response behavior is explicit:

1. The arbiter asserts `request_valid` only for the selected lane.
2. A request is accepted when `request_valid && request_ready`.
3. On acceptance, `pending_mask[selected_lane]` is cleared, `accepted_mask[selected_lane]` is set, and `current_lane` is latched.
4. The arbiter waits for `response_valid && (response_lane == current_lane)`.
5. For LOAD, response data is written only to `response_lane`; accepted state is cleared and completed state is set.
6. For STORE, the matching acknowledgment/response completes the write; accepted state is cleared and completed state is set.
7. The arbiter cannot present an accepted lane again until reset or a new instruction.

A response with no matching accepted lane is stale and is ignored. This prevents a delayed response from a previous reset or transaction from completing the wrong lane.

The PC remains stalled through matching completion. `MemBusy` is asserted until `completed_mask == required_mask` and no accepted request remains.

## 8. Stall Conditions

The processor stalls if:

- `MemRead` or `MemWrite` has not completed all required lane requests;
- `request_valid` is asserted but `request_ready` is false;
- a request was accepted but `response_valid` is false;
- load writeback for the selected lane is pending;
- the barrier controller has not released;
- an illegal instruction or misaligned access is active;
- reset or HALT state is active.

The PC, pending memory mask, barrier state, and selected lane must remain stable during stalls.

## 9. Memory Completion

An instruction-level memory-complete condition is:

```text
completed_lane_mask == required_lane_mask
&& no accepted request remains pending
&& no response currently requires writeback
```

For a full 4-lane STORE or LOAD, `completed_lane_mask == 4'b1111`.

Memory completion may use a separate pending mask and accepted mask to distinguish:

- requests not yet selected;
- requests accepted and waiting for response;
- responses completing writeback;
- requests fully complete.

## 10. Barrier Semantics

A BAR executes in lockstep from the shared PC.

The barrier is released only when:

```text
arrival_mask == active_lane_mask
&& prior_memory_complete
```

In the initial 4-lane implementation, `active_lane_mask = 4'b1111`.

A barrier does not flush or reorder memory on its own. It provides a sequencing boundary using the already-blocking memory model:

- prior memory instructions must finish;
- all lanes must encounter the same BAR instruction;
- PC advance remains blocked until release;
- all lanes then execute the first instruction after BAR.

No thread can escape a barrier while the PC remains held.

## 11. Arithmetic Wraparound

ADD and SUB are modulo $2^{32}$:

```text
0xFFFFFFFF + 1 = 0x00000000
0x00000000 - 1 = 0xFFFFFFFF
```

No arithmetic overflow flag is generated in the initial ISA. Bitwise operations preserve 32-bit width.

ADDI sign-extends the 12-bit immediate and also wraps modulo $2^{32}$.

## 12. Simultaneous Requests

At a LOAD or STORE, all lanes may generate independent requests. The memory arbiter serializes them because the data memory has one port.

Example addresses:

```text
lane0: base + 0
lane1: base + 4
lane2: base + 8
lane3: base + 12
```

The processor must not attempt to issue all requests simultaneously into a single-port memory.

## 13. Same-Address Access

If multiple lanes use the same address:

- LOAD requests may return the same value.
- STORE requests write potentially different values.
- The arbiter defines a deterministic winner/order.
- A subsequent LOAD cannot be decoded until prior STORE completion.

The initial model does not merge same-address requests. Merging would require a second architecture decision and may produce incorrect STORE semantics.

## 14. Reset Behavior

Reset is synchronous or asynchronous only as explicitly selected in RTL. Phase 2 specifies the following reset effects:

- PC = 0;
- halted state = 0;
- illegal/misaligned state = 0;
- pending lane mask = 0;
- completed lane mask = 0;
- accepted lane mask = 0;
- selected lane = 0;
- request valid = 0;
- barrier arrival mask = 0;
- barrier state = idle;
- register files = 0;
- lane Thread IDs remain 0, 1, 2, 3.

A response arriving after reset is ignored and must not write a register or alter memory.

## 15. HALT and Program Termination

HALT sets the shared processor halted state. It does not reset memory or register state.

While halted:

- PCEn is zero;
- instruction fetch should be inhibited;
- memory requests should be inactive;
- all register state remains observable;
- reset returns execution to PC 0.

There is no host exit code or debug console in the initial architecture.

## 16. Lockstep Instruction Execution

One instruction is decoded per PC. All lanes apply the shared control signals to lane-private state.

Arithmetic and TID execute on every lane. LOAD and STORE execute independent lane addresses and are serialized through memory. BAR synchronizes all lanes and waits for prior memory completion.

The architecture does not currently permit one lane to execute an instruction with a private PC.
