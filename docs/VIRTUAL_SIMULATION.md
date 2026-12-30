# LISA Phase 2 Virtual Cycle Traces

These traces are architectural models. They are not executed RTL or laboratory simulation results.

## Common State

- `pending_mask[i]`: lane i request has not yet been accepted.
- `accepted_mask[i]`: lane i request was accepted and awaits response.
- `completed_mask[i]`: lane i request completed successfully.
- Exactly one accepted lane may be set.
- `InstructionComplete = 1` only after all required state, responses, and writebacks are complete.
- `PCEn = !Fault && !Halted && !Reset && InstructionComplete`.

## ADD Cycle Trace

Instruction: `ADD x3,x1,x2` at PC 0.

| Cycle | PC | Lane 0 | Lane 1 | Lane 2 | Lane 3 | InstructionComplete | PC action |
|---:|---:|---:|---:|---:|---:|---:|---|
| C0 | 0 | write x3 = x1 + x2 | write x3 = x1 + x2 | write x3 = x1 + x2 | write x3 = x1 + x2 | 1 | PC=4 |

Non-LOAD writes use `InstructionComplete` and pulse once per lane.

## TID Cycle Trace

Instruction: `TID x1` at PC 4.

| Cycle | Lane 0 x1 | Lane 1 x1 | Lane 2 x1 | Lane 3 x1 | InstructionComplete | PC action |
|---:|---:|---:|---:|---:|---:|---|
| C0 | 0 | 1 | 2 | 3 | 1 | PC=8 |

## Four-Lane LOAD Cycle Trace

Instruction: `LOAD x4,0(x5)`, lane addresses 0x100, 0x104, 0x108, 0x10C.

| Cycle | pending | accepted | completed | Selected lane | Response | Lane write | PC action |
|---|---|---|---|---|---|---|---|
| C0 | 0000 | 0000 | 0000 | — | EXEC → CHECK | none | hold |
| C1 | 1111 | 0000 | 0000 | 0 | check aligned | none | hold |
| C2 | 1110 | 0001 | 0000 | 0 | accepted | none | hold |
| C3 | 1110 | 0000 | 0001 | 0 | response A | lane 0 writes A | hold |
| C4 | 1100 | 0010 | 0001 | 1 | accepted | lane 1 accepted | hold |
| C5 | 1100 | 0000 | 0011 | 1 | response B | lane 1 writes B | hold |
| C6 | 1000 | 0100 | 0011 | 2 | accepted | lane 2 accepted | hold |
| C7 | 1000 | 0000 | 0111 | 2 | response C | lane 2 writes C | hold |
| C8 | 0000 | 1000 | 0111 | 3 | accepted | lane 3 accepted | hold |
| C9 | 0000 | 0000 | 1111 | 3 | response D | lane 3 writes D | PC advances |

For LOAD:

```text
RegWriteEnable[i] = RegWriteIntent && rd != 0 && !Fault && !Halted
                    && !Reset && LoadResponseValid[i]
```

Earlier lanes write independently as their validated responses arrive. Lane 3 completion makes `InstructionComplete` true and allows PC advance.

## Four-Lane STORE Cycle Trace

The STORE table starts at CHECK, one edge after EXEC. C8 here is C9 relative to EXEC. All traces assume immediate readiness and one-cycle response latency. Masks are post-edge.

| Cycle | pending | accepted | completed | Selected lane | Memory action | PC action |
|---|---|---|---|---|---|---|
| C0 | 1111 | 0000 | 0000 | 0 | present write | hold |
| C1 | 1110 | 0001 | 0000 | 0 | wait response | hold |
| C2 | 1110 | 0000 | 0001 | 1 | present write | hold |
| C3 | 1100 | 0010 | 0001 | 1 | wait response | hold |
| C4 | 1100 | 0000 | 0011 | 2 | present write | hold |
| C5 | 1000 | 0100 | 0011 | 2 | wait response | hold |
| C6 | 1000 | 0000 | 0111 | 3 | present write | hold |
| C7 | 0000 | 1000 | 0111 | 3 | wait response | hold |
| C8 | 0000 | 0000 | 1111 | none | complete | PC advances |

An accepted STORE is never reissued. Same-address stores execute in lane order 0, 1, 2, 3.

## BAR Cycle Trace

At a BAR PC after all prior memory operations complete:

| Cycle | PC | MemoryBusy | prior_memory_complete | InstructionComplete | PC action |
|---|---:|---|---|---|---|
| C0 | BAR | 0 | 1 | 0 | hold |
| C1 | BAR | 0 | 1 | 1 | PC=BAR+4 |

No lane arrival register or dedicated barrier controller is needed under lockstep shared-PC execution.

## Reset During Memory Access

Before reset: lane 1 LOAD is accepted, `pending=1101`, `accepted=0010`, `completed=0001`.

| Cycle | Reset | pending | accepted | completed | response_valid | PC/action |
|---|---|---|---|---|---|---|
| C0 | 1 | 0000 | 0000 | 0000 | 0 | PC=0 |
| C1 | 1 | 0000 | 0000 | 0000 | 0 | hold reset |
| C2 | 0 | 0000 | 0000 | 0000 | 0 | restart possible |
| C3 | 0 | 1111 | 0000 | 0000 | 0 | post-reset instruction may issue |

The memory reset contract cancels pre-reset activity and withholds pre-reset responses. No transaction ID is required for the baseline.

## Misaligned STORE Cycle Trace

Lane 0 address = 0x300, lane 1 address = 0x305.

| Cycle | Fault check | request_valid | memory write | register write | PC/action |
|---|---|---|---|---|---|
| C0 | lane 1 misaligned | 0 | none | none | latch MISALIGNED_MEMORY |
| C1 | fault held | 0 | none | none | PC held |

All active lanes are validated before any request is issued.

## Back-to-Back Memory Instruction Trace

Example: LOAD followed by STORE.

| Cycle range | Instruction state | pending/accepted/completed | PC/action |
|---|---|---|---|
| C0-C8 | LOAD | through lane 3 acceptance | hold |
| C9 | LOAD complete | 0000/0000/1111 | PC advances |
| C10-C19 | STORE | fixed-priority lane 0 through lane 3 | hold, then advance |

The second memory instruction cannot decode as active memory state until the first LOAD has completed every response and lane writeback.
