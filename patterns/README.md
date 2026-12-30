# Architecture pattern catalog

These [FINOS CALM 1.4 patterns](https://calm.finos.org/core-concepts/patterns/) describe small, vendor-neutral reference topologies. Each template represents **one variant**. The IDs below are lookup keys, not priority scores. Select by need, then apply the [control priorities](../controls/README.md#review-priority) to the risks that remain.

## Selection guide

| Decision | Start with | Choose differently when |
| --- | --- | --- |
| How should I structure an application? | [Three-tier or ports and adapters](#application-structure) | Keep a simple in-process design if no independent boundary is justified. |
| How should clients reach capabilities? | [Routing, aggregation or translation](#integration-and-evolution) | Direct calls are simpler for one stable API. |
| Who should process each item? | [Messaging patterns](#messaging) | Competing workers share a workload; subscribers each need their own copy. |
| What is the authoritative state? | [Data patterns](#data-and-consistency) | Start with one transactional store unless read scale, history or partitioning warrants more. |
| How should failures be contained? | [Resilience patterns](#resilience-and-operations) | A deadline and clear error may be enough for a noncritical dependency. |

### Application structure

| ID and template | Use when | Cost or limitation | Verify beyond the diagram | Related controls | Reference |
| --- | --- | --- | --- | --- | --- |
| [PAT-001 Three-tier](structure/three-tier.pattern.json) | Web presentation, business operations and persistence have distinct responsibilities. | Each tier adds a boundary; simple applications may not need separate hosts. | Check that the client cannot access the database directly. | [ARC-003](../controls/architecture/arc-003.requirement.json), [SEC-043](../controls/security/platform-protection/sec-043.requirement.json) | [FINOS](https://calm.finos.org/core-concepts/patterns/) |
| [PAT-002 Ports and adapters](structure/ports-and-adapters.pattern.json) | Domain behavior must run independently of delivery or storage technology. | Port definitions and adapters add maintenance. Logical roles need not be separate deployments. | Replace the storage adapter in a test; verify that the core owns the port and imports no concrete adapter. | [ARC-003](../controls/architecture/arc-003.requirement.json), [ARC-009](../controls/architecture/arc-009.requirement.json) | [Hexagonal architecture](https://github.com/mehdihadeli/awesome-software-architecture/blob/main/docs/software-architecture/architecture-patterns/hexagonal-architecture.md) |
| [PAT-003 Pipes and filters](structure/pipes-and-filters.pattern.json) | Processing stages can be independently replaced or reused. | Intermediate formats and partial failures complicate retries. | Reprocess an interrupted batch and reconcile rejected and completed items. | [ARC-004](../controls/architecture/arc-004.requirement.json), [ARC-006](../controls/architecture/arc-006.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/pipes-and-filters) |

### Integration and evolution

| ID and template | Use when | Cost or limitation | Verify beyond the diagram | Related controls | Reference |
| --- | --- | --- | --- | --- | --- |
| [PAT-004 Gateway routing](integration/gateway-routing.pattern.json) | One endpoint selects a backend for each request. | Central routing adds latency and a shared failure point. | Verify route isolation and independent authorization at each backend. | [SEC-003](../controls/security/identity-access/sec-003.requirement.json), [ARC-004](../controls/architecture/arc-004.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/gateway-routing) |
| [PAT-005 Gateway aggregation](integration/gateway-aggregation.pattern.json) | One client response requires data from multiple APIs. | The slowest dependency can dominate latency. | Delay one dependency and verify the specified deadline and partial-result policy. | [PERF-001](../controls/performance/perf-001.requirement.json), [OPS-007](../controls/operational/ops-007.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/gateway-aggregation) |
| [PAT-006 Anti-corruption layer](integration/anti-corruption-layer.pattern.json) | An external model conflicts with local business semantics. | Translation rules must evolve with both contracts. | Check unit conversions, unknown values and error mapping against agreed examples. | [ARC-004](../controls/architecture/arc-004.requirement.json), [ARC-005](../controls/architecture/arc-005.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer) |
| [PAT-007 Strangler Fig](integration/strangler-fig.pattern.json) | Replace a legacy capability incrementally behind a stable entry point. | Coexistence requires clear ownership and a retirement plan. | Switch one route back and reconcile writes before retiring the old implementation. | [ARC-011](../controls/architecture/arc-011.requirement.json), [OPS-004](../controls/operational/ops-004.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/strangler-fig) |
| [PAT-008 Asynchronous request-reply](integration/async-request-reply.pattern.json) | Work exceeds the interactive request deadline and clients can poll. | Status storage, expiration and polling add load. | Follow an accepted operation to success, failure and expiry; acceptance alone is not success. | [ARC-016](../controls/architecture/arc-016.requirement.json), [SEC-010](../controls/security/capability-governance/sec-010.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/asynchronous-request-reply) |

### Messaging

| ID and template | Use when | Cost or limitation | Verify beyond the diagram | Related controls | Reference |
| --- | --- | --- | --- | --- | --- |
| [PAT-009 Queue-based load leveling](messaging/queue-load-leveling.pattern.json) | Short demand spikes exceed processing capacity. | A queue delays work; it cannot fix sustained undercapacity. | Pause consumption and measure admission behavior, oldest item age and drain time. | [ARC-017](../controls/architecture/arc-017.requirement.json), [PERF-003](../controls/performance/perf-003.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/queue-based-load-leveling) |
| [PAT-010 Competing consumers](messaging/competing-consumers.pattern.json) | Independent work items can be distributed across workers. | Completion order can change and redelivery is possible. | Stop a worker before acknowledgment and verify one business effect after redelivery. | [ARC-006](../controls/architecture/arc-006.requirement.json), [OPS-008](../controls/operational/ops-008.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/competing-consumers) |
| [PAT-011 Publish-subscribe](messaging/publish-subscribe.pattern.json) | Several independent subscribers need the same fact. | Each subscriber needs its own delivery and recovery policy. | Stop one subscriber and verify the other progresses and the first can catch up. | [ARC-004](../controls/architecture/arc-004.requirement.json), [ARC-006](../controls/architecture/arc-006.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/publisher-subscriber) |
| [PAT-012 Transactional outbox](messaging/transactional-outbox.pattern.json) | A local update and its publication intent must commit together. | A relay adds lag and may publish duplicates. | Stop the relay after commit, resume it and verify delivery; roll back another change and verify no event. | [ARC-014](../controls/architecture/arc-014.requirement.json), [ARC-006](../controls/architecture/arc-006.requirement.json) | [AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) |
| [PAT-013 Orchestrated saga](messaging/orchestrated-saga.pattern.json) | A workflow spans local transactions with compensating actions. | Intermediate states are visible; compensation cannot undo every effect. | Interrupt each step and verify compensation or a tracked manual resolution. | [ARC-007](../controls/architecture/arc-007.requirement.json), [ARC-012](../controls/architecture/arc-012.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/saga) |

### Data and consistency

| ID and template | Use when | Cost or limitation | Verify beyond the diagram | Related controls | Reference |
| --- | --- | --- | --- | --- | --- |
| [PAT-014 Cache-aside](data/cache-aside.pattern.json) | Repeated reads justify caching and bounded staleness is acceptable. | Cold starts and invalidation races can increase load or return stale data. | Change a record during a cache miss and measure stale visibility and origin load. | [ARC-015](../controls/architecture/arc-015.requirement.json), [PERF-002](../controls/performance/perf-002.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside) |
| [PAT-015 CQRS](data/cqrs.pattern.json) | Commands and queries need different models. This variant projects to a separate read store. | Projection delay complicates read-after-write behavior. Separate stores are not required by CQRS. | Rebuild the projection and compare results and lag with the authoritative store. | [ARC-005](../controls/architecture/arc-005.requirement.json), [PERF-003](../controls/performance/perf-003.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/cqrs) |
| [PAT-016 Event sourcing](data/event-sourcing.pattern.json) | Reconstructing state from business history is essential. | Event evolution, replay and deletion obligations complicate operations. | Replay old and new event versions without repeating external effects; compare reconstructed state. | [ARC-005](../controls/architecture/arc-005.requirement.json), [SEC-013](../controls/security/data-protection/sec-013.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) |
| [PAT-017 Sharding](data/sharding.pattern.json) | A single store cannot meet measured capacity requirements and a partition key exists. | Hot partitions and cross-shard operations complicate growth. | Measure skew and verify routing and record integrity during rebalancing. | [PERF-006](../controls/performance/perf-006.requirement.json), [ARC-005](../controls/architecture/arc-005.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/sharding) |

### Resilience and operations

| ID and template | Use when | Cost or limitation | Verify beyond the diagram | Related controls | Reference |
| --- | --- | --- | --- | --- | --- |
| [PAT-018 Circuit breaker](resilience/circuit-breaker.pattern.json) | Persistent failures make repeated calls counterproductive. | Thresholds can suppress useful requests; the breaker may be an in-process policy. | Exercise closed, open and half-open states and bound recovery probes. | [OPS-007](../controls/operational/ops-007.requirement.json), [SEC-028](../controls/security/execution-safety/sec-028.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker) |
| [PAT-019 Bulkhead](resilience/bulkhead.pattern.json) | One blocked dependency must not exhaust capacity for another. | Dedicated pools can leave capacity idle. | Saturate one pool and measure throughput and wait time on the unaffected path. | [OPS-007](../controls/operational/ops-007.requirement.json), [PERF-005](../controls/performance/perf-005.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead) |
| [PAT-020 Health endpoint monitoring](resilience/health-endpoint.pattern.json) | A monitor must distinguish routing readiness from process failure. | Deep checks can amplify outages or reveal sensitive details. | Disable a dependency and confirm traffic drains without a restart loop or diagnostic disclosure. | [OPS-011](../controls/operational/ops-011.requirement.json), [OPS-002](../controls/operational/ops-002.requirement.json) | [Azure](https://learn.microsoft.com/en-us/azure/architecture/patterns/health-endpoint-monitoring) |

## Using a pattern

Run from the repository root with the FINOS CALM CLI installed. Choose an unused output path outside the catalog.

```sh
calm validate -p patterns/data/cache-aside.pattern.json --strict
calm generate -p patterns/data/cache-aside.pattern.json -o cache-example.json
calm validate -p patterns/data/cache-aside.pattern.json -a cache-example.json --strict
```

The templates fix role IDs, names, types, directed connections and array order using `prefixItems` and exact counts. `connects` describes logical interaction, not deployment, timing or transaction guarantees. Queues, filters and policies use logical service roles. A consumer polling a queue points to the queue; push delivery points from the broker to the subscriber.

Validate one matching slice at a time. These are not overlays: a larger architecture will fail the exact counts. For a composite design, create a project-specific pattern with reconciled IDs and edges, then validate against that pattern. For example, combine PAT-012 and PAT-011 by sharing the broker. Do not infer exactly-once delivery from either template.

## Adding a pattern

Assign the next unused PAT ID, register a row with context, trade-offs, a behavioral check, control links and a source, and add a uniquely named `.pattern.json` under the appropriate folder. Keep stable identifiers, require both arrays, and reference the CALM 1.4 core node and relationship definitions. Run `npm run build` to refresh the counts, then both [verification commands](../README.md#verifying-a-change). They generate from every template and confirm that removing a role or redirecting an endpoint is rejected.

The [Awesome Software Architecture collection](https://github.com/mehdihadeli/awesome-software-architecture), [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/patterns/) and [FINOS pattern guide](https://calm.finos.org/core-concepts/patterns/) inform this catalog. The specific role counts and example connections are local design choices, not mandates from those sources.
