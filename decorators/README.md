# CALM decorator examples

A decorator is an instance, not a schema. It attaches changing information to a model without editing the model. The corresponding [standards](../standards/README.md) define what each instance must contain. These records are **fictional examples**, not deployments, approved exceptions or proof of compliance. `example:` values are illustrative references.

## Catalog

| ID and example | Payload standard | Intended use | Related control |
| --- | --- | --- | --- |
| [DEC-001 Decision review](architecture/decision-review.decorator.json) | [Schema](../standards/decorators/architecture/decision-review.decorator.standard.json) | Current disposition and reviewer role for a decision | [ARC-002](../controls/architecture/arc-002.requirement.json) |
| [DEC-002 Cost observation](architecture/cost-observation.decorator.json) | [Schema](../standards/decorators/architecture/cost-observation.decorator.standard.json) | Monthly attributed cost with currency and cost center | [ARC-008](../controls/architecture/arc-008.requirement.json) |
| [DEC-003 Control review](compliance/control-review.decorator.json) | [Schema](../standards/decorators/compliance/control-review.decorator.standard.json) | Dated outcome and evidence location for a control | [CMP-008](../controls/compliance/cmp-008.requirement.json) |
| [DEC-004 Exception request](compliance/exception-request.decorator.json) | [Schema](../standards/decorators/compliance/exception-request.decorator.standard.json) | Proposed expiry, accountable role and compensating measure; no approval implied | [CMP-008](../controls/compliance/cmp-008.requirement.json) |
| [DEC-005 Benchmark](performance/benchmark.decorator.json) | [Schema](../standards/decorators/performance/benchmark.decorator.standard.json) | Measured latency and throughput for a specific flow | [PERF-001](../controls/performance/perf-001.requirement.json) |
| [DEC-006 Capacity observation](performance/capacity-observation.decorator.json) | [Schema](../standards/decorators/performance/capacity-observation.decorator.standard.json) | Measured resource utilization over a window | [PERF-004](../controls/performance/perf-004.requirement.json) |
| [DEC-007 Support](operational/support.decorator.json) | [Schema](../standards/decorators/operational/support.decorator.standard.json) | Runbook, dashboard and escalation links | [OPS-002](../controls/operational/ops-002.requirement.json) |
| [DEC-008 Release record](operational/release-record.decorator.json) | [Schema](../standards/decorators/operational/release-record.decorator.standard.json) | Environment, artifact, change and rollback references | [OPS-004](../controls/operational/ops-004.requirement.json) |
| [DEC-009 Risk review](security/risk-review.decorator.json) | [Schema](../standards/decorators/security/risk-review.decorator.standard.json) | Threat scenario, disposition, owner and mitigation reference | [SEC-015](../controls/security/communications/sec-015.requirement.json) |
| [DEC-010 Provenance record](security/provenance-record.decorator.json) | [Schema](../standards/decorators/security/provenance-record.decorator.standard.json) | Inventory, attestation and verification for an artifact | [SEC-036](../controls/security/release-assurance/sec-036.requirement.json) |

## Retarget an example

1. Copy an instance into the consuming project. Give it a unique `unique-id` and resolve `$schema` to its typed schema. Keep `type` unchanged.
2. Set `target` to the document, not the pattern that generated it. The examples resolve paths relative to the instance. Pin the relevant model revision when retaining historical records.
3. Set `applies-to` to existing element IDs. Most examples target the [architecture](examples/cache-aside.architecture.json). DEC-005 targets the [cache-miss flow](examples/cache-miss.flow.json), whose `architecture-url` resolves relative to that flow. The flow's transitions refer to architecture relationships.
4. Replace `data` with verified values or references to access-controlled records. Do not copy credentials, personal records or raw logs. Validate the instance against the typed schema and check target resolution separately. See [verification commands](../standards/README.md#verify-the-examples).

The [CALM 1.4 base decorator](https://calm.finos.org/release/1.4/meta/decorators.json) permits whole-document scope when `applies-to` is absent or empty. These local profiles require explicit elements and a single target kind to prevent accidental broad scope. For generic deployment timing and status, prefer the [FINOS deployment standard](https://calm.finos.org/standards/deployment/1.0/deployment.decorator.standard.json); DEC-008 addresses release traceability instead. See [FINOS decorator guidance](https://calm.finos.org/core-concepts/decorators/) for other extension options.
