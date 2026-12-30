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

Before a LOAD or STORE request is issued, the arbiter/controller validates all active lane effective addresses:

```text
all_aligned = AND over active lanes (effective_address_lane[1:0] == 0)
```

If any active lane is misaligned:

- set `Fault = MISALIGNED_MEMORY`;
- issue no `request_valid` to memory;
- perform no register writes and no memory writes;
- set `MemoryBusy = 0` and `PCEn = 0`;
- hold PC and instruction address;
- enter a latched fault state that remains until reset or an approved fault-handler policy.

Example: lane 0 effective address 0x100 and lane 1 effective address 0x105 are validated for one STORE. Lane 1 is misaligned, so the instruction produces no lane 0 or lane 1 write request, no memory write, no register writeback, and no PC advance. Lane 0 is not partially executed.

If a trap policy is later implemented, it will require a trap PC and trap state. No trap vector is specified in Phase 2.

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

The masks have exact meanings:

- `pending_mask[i] = 1`: lane i request has not yet been accepted.
- `accepted_mask[i] = 1`: lane i request was accepted and is awaiting response.
- `completed_mask[i] = 1`: lane i request completed successfully.

On acceptance: clear `pending_mask[i]` and set `accepted_mask[i]`. On response completion: clear `accepted_mask[i]` and set `completed_mask[i]`. Exactly one accepted bit may be set.

Each lane produces at most one write request. The arbiter processes them serially with fixed priority:

1. initialize `pending_mask` to the active lane mask at instruction decode;
2. select the lowest set lane in `pending_mask`: lane 0, then lane 1, then lane 2, then lane 3;
3. latch that lane in `selected_lane` and present address/data with `request_valid`;
4. wait for `request_ready`; do not modify `pending_mask` while the request is unaccepted;
5. on acceptance, clear `pending_mask[selected_lane]` and set `accepted_mask[selected_lane]`;
6. keep `request_valid = 0` during the outstanding transaction;
7. wait for a matching response/acknowledgment;
8. on a successful response, clear `accepted_mask[i]` and set `completed_mask[i]`; for LOAD, perform lane i writeback in the same completing cycle unless rd is x0;
9. select the next lowest pending lane after completion.

An accepted STORE is never reissued. A pending STORE address/data pair is latched with the selected lane and remains unchanged until response completion.

For a store instruction, same-address requests execute in lane order 0, 1, 2, 3. The completed order is therefore also lane order, so lane 3 is the final value at that address.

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
read_data[31:0]       32-bit
```

The request and response behavior is explicit:

1. The arbiter asserts `request_valid` only for the selected lane.
2. A request is accepted when `request_valid && request_ready`.
3. On acceptance, `pending_mask[selected_lane]` is cleared and `accepted_mask[selected_lane]` is set.
4. The arbiter has exactly one accepted transaction and waits for `response_valid` for that transaction.
5. For LOAD, `LoadResponseValid[selected_lane]` is asserted for the completing cycle; clear `accepted_mask[selected_lane]`, set `completed_mask[selected_lane]`, and perform validated lane-local writeback to `rd` unless rd is x0.
6. For STORE, the matching acknowledgment/response completes the write; accepted state is cleared and completed state is set.
7. The arbiter cannot present the accepted lane again during the outstanding transaction.

Transaction IDs are not necessary in this design because only one request is outstanding and reset cancels pre-reset memory activity.

This requires the following memory reset contract:

- assertion of reset cancels every in-flight request;
- the memory discards or withholds responses for pre-reset requests;
- no `response_valid` is returned for a pre-reset transaction after reset is released;
- a request accepted after reset is the only request that may receive a response;
- the processor ignores a response unless the accepted mask contains the selected lane.

Cycle-by-cycle reset example:

```text
Before reset: lane 0 STORE accepted, pending=1110, accepted=0001, completed=0000.
C0: Reset asserted. Processor clears all masks and request_valid; memory cancels lane 0 write.
C1: Reset remains asserted. Pre-reset response is withheld and response_valid=0.
C2: Reset released. Processor starts the post-reset instruction stream at PC 0.
C3: New lane 0 LOAD request may be issued; pending and accepted masks are initialized anew.
C4: Lane 0 request is accepted and accepted_mask=0001.
C5: Only a post-reset response is recognized; it cannot be confused with the canceled old response.
```

If the laboratory memory cannot guarantee cancellation/withholding, transaction IDs must be restored; the present baseline does not include IDs under the chosen reset contract.

The PC remains stalled through matching completion. `MemBusy` is asserted until `completed_mask == required_mask` and no accepted request remains.

Zero-cycle memory responses are not supported: `request_valid && request_ready` at clock C causes acceptance, and `response_valid` is recognized only on a later clock edge C+1 or later. This keeps request, acceptance, response, and load writeback as distinct state transitions.

Fixed-priority starvation cannot occur within a finite memory instruction while memory responds: lane 0 finishes before lane 1 is selected, lane 1 before lane 2, and lane 2 before lane 3. If a lane is active, it remains pending until acceptance and then remains accepted until response, and no later lane can block a higher-priority lane. A lower-priority lane can wait at most for the completion of lanes 0 through its immediate predecessor.

## 8. Stall Conditions

The processor stalls if:

- `MemRead` or `MemWrite` has not completed all required lane requests;
- `request_valid` is asserted but `request_ready` is false;
- a request was accepted but `response_valid` is false;
- load writeback for the selected lane is pending;
- the BAR PC hold has not released;
- an illegal instruction or misaligned access is active;
- reset or HALT state is active.

Hold PC and the instruction during a multi-cycle operation. Continue clocking the controller and masks. In REQUEST with ready low, keep valid, lane, address, direction and data stable. In WAIT without a response, hold the accepted lane and issue no new request. Reset overrides these holds. On the final response edge update writeback, completion and PC together.

## 9. Memory Completion

An instruction-level memory-complete condition is:

```text
last_response = WAIT && response_valid && accepted_mask[selected_lane]
                && pending_mask == 0
```

For a full 4-lane STORE or LOAD, `completed_mask == 4'b1111`.

Memory completion may use a separate pending mask and accepted mask to distinguish:

- requests not yet selected;
- requests accepted and waiting for response;
- responses completing writeback;
- requests fully complete.

## 10. Barrier Semantics

A BAR executes in lockstep from the shared PC. Because every active lane encounters the same BAR instruction at the same PC, an arrival mask or dedicated barrier controller is unnecessary in the initial implementation.

The barrier is released only when:

```text
prior_memory_complete
```

All lanes are already synchronized at the shared PC. The PC is held at BAR until `InstructionComplete` and `BarrierRelease` are true.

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
- barrier PC hold = 0;
- register files = 0;
- lane Thread IDs remain 0, 1, 2, 3.

A pre-reset response is invalid under the memory reset contract: reset cancels in-flight memory activity and the memory withholds/discards pre-reset responses. After reset is released, a processor response is accepted only if the accepted mask currently contains the selected lane. No transaction ID is required. If a future memory implementation cannot guarantee reset cancellation, transaction IDs must be added as a separate request/response correlation mechanism.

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
