# System design

## Goals and non-goals
Provide a fixed, reproducible creative planning pipeline, bounded graph evidence and operator-driven release experiments. Preserve clear boundaries between creative output, functional assessment and approval. No autonomous system modification, model training, rendering or social distribution.

## Architecture
The HTTP layer authenticates and validates the request. Store.call is the second role boundary and derives all SQL predicates from tenant identity. Each transaction observes a consistent active strategy. The fixed runtime produces a storyboard skeleton and records source IDs. All domain role names are provenance labels for deterministic guidance, not independent model agents.

![Runtime](graphics/runtime.svg)

## Experiment sequence
The baseline is the active immutable strategy. The evaluator runs five synthetic tasks using a fixed evidence fixture; every check is recorded. An aggregate improvement plus no check regression is necessary for eligibility. The reviewer rechecks eligibility inside the same transaction as the pointer update. An intervening activation makes an old experiment stale. Rollback may only select an approved version. The benchmark is deliberately small and susceptible to ceiling effects; no inference about creativity or intelligence growth is warranted.

![Review](graphics/gates.svg)

## Graph design
Memory is limited to 1,000 records and 4,000 edges per tenant. Lexical overlap ranks seeds; expansion uses indexed tenant-and-source keys and bounded per-node adjacency scans. Maximum two hops and eight results. Missing matches return no evidence. Foreign keys and tenant predicates prevent cross-tenant traversal. The graph stores user-entered text, not embeddings or model weights.

## Capacity and consistency
One SQLite writer serializes transactions; WAL and busy timeout provide bounded contention behavior. Even reads in Store.call acquire the write lock, a deliberate simplicity tradeoff. HTTP allows at most 16 concurrent handlers and 16 KiB JSON requests. Overload closes connections; production gateways should instead return 429/503, enforce per-tenant quotas and request deadlines. Plans, feedback and experiment retention need operator quotas and lifecycle management before public use.

Future scaling design: PostgreSQL with row-level security, bounded worker queues, object-store media with scoped access, outbox-driven jobs, idempotency keys, tracing, independent evaluator service and reviewer identity federation. None of those distributed components are implemented here.
