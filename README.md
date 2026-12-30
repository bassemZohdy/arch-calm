# Reusable CALM architecture catalog

For a service or Docker builder, see [using the versioned package](#using-the-versioned-package). The linked guides, scripts and fictional examples below live in the source checkout, not the schema package.

| Question | Catalog | What it defines |
| --- | --- | --- |
| What connects to what? | [20 patterns](patterns/README.md) | Reusable topologies |
| What must a design declare? | [20 standards](standards/README.md) | 10 component contracts and 10 decorator payload contracts |
| What must we demonstrate? | [100 controls](#control-catalog) | Outcomes, priorities and evidence requirements |
| What changes independently of the design? | [10 decorator examples](decorators/README.md) | External records bound to architecture or flow IDs |

Use the [pattern catalog](patterns/README.md) to choose a design and the [control catalog](#control-catalog) to specify what it must demonstrate. A pattern is a candidate solution, not a requirement or evidence of compliance.

1. Start with a quality scenario and compare the simplest viable design with the [pattern selection guide](patterns/README.md#selection-guide).
2. [Generate and validate a CALM architecture](patterns/README.md#using-a-pattern) from the selected template. Record trade-offs and deviations in a decision record.
3. Select [component standards](standards/README.md) for the relevant nodes and relationships. Follow related control links and [attach requirements](#using-a-requirement) with project-specific evidence.
4. Attach changing context using [decorators](decorators/README.md). Follow the [worked example](standards/README.md#verify-the-examples) to check schemas and references separately from the architecture.

For example, [Transactional Outbox](patterns/messaging/transactional-outbox.pattern.json) addresses the gap between committing a change and publishing an event. [ARC-014](controls/architecture/arc-014.requirement.json) checks publication after interruption; [ARC-006](controls/architecture/arc-006.requirement.json) separately checks consumer replay.

## Control catalog

| Control set | Scope | Status |
| --- | --- | --- |
| [Architecture](controls/architecture/) | Design decisions, boundaries, contracts, data and cost | 17 controls |
| [Compliance](controls/compliance/) | Obligations, processing purposes and assurance | 12 controls |
| [Performance](controls/performance/) | Latency, throughput, scaling and regression | 12 controls |
| [Operational](controls/operational/) | Reliability, monitoring, failure isolation and deployment | 14 controls |
| [Security](controls/security/) | Protect identities, data, services and AI workflows | 45 controls |

Each set has its own sequence starting at 001. The [security index](#security-index) groups SEC IDs by subcategory within a single sequence. Use the full ID, including its prefix, when referencing a control. Security subfolders share the CALM group `security`.

## Review priority

First establish which controls apply. Within each category or security subcategory, review **P1 before P2 before P3**, then follow ID order within a tier. IDs identify controls, not severity. The security index stays in numeric order for lookup.

| Priority | Review when | Reason |
| --- | --- | --- |
| P1 - Critical | Before committing to a design or enabling the affected capability | Establish essential constraints or prevent unauthorized access, irreversible harm, material outages or missed obligations. |
| P2 - High | During implementation and before production readiness approval | Verify safeguards and operational behavior under realistic conditions. |
| P3 - Lifecycle | Plan during design; verify before the relevant growth, transition or retirement milestone | Validate longer-term assumptions when the triggering scenario is known. |

These are suggested review priorities, not risk scores or permission to skip a check. Bring prerequisites forward. Binding obligations, safety requirements and critical service targets take precedence over the defaults. For example, treat PERF-003 as P1 for time-critical data, SEC-020 as P1 where harmful content creates a safety risk, and ARC-010 as P1 before entering a hard-to-reverse supplier agreement. Record project-specific changes and their rationale in the consuming architecture.

## Common architecture controls

Select controls by risk and system behavior, not by a fixed quota. For each applicable row, record the project-specific targets, boundaries and enforcement mechanism in `implementation`. The two named checks require separate evidence references. Use the folder name as the CALM control group, for example `performance` instead of `security` in the [example](#using-a-requirement).

### Architecture

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [ARC-001](controls/architecture/arc-001.requirement.json) | P1 | Quality scenarios | Express critical stakeholder expectations as measurable architecture scenarios. | `scenario`: Identify the stimulus, operating conditions, expected response and pass threshold for each critical journey. | `verification`: Link each scenario to a design decision and a repeatable measurement or review. | Original |
| [ARC-003](controls/architecture/arc-003.requirement.json) | P1 | Component boundaries | Assign ownership and define permitted dependencies for each component. | `ownership`: Match deployed components to responsibilities, owners and dependency records. | `boundaries`: Compare observed dependencies with approved directions and resolve undocumented coupling. | Original |
| [ARC-005](controls/architecture/arc-005.requirement.json) | P1 | Data authority | Identify the authoritative source and consistency rules for shared records. | `authority`: Map each record type to its owner, permitted writers and consistency target. | `reconciliation`: Demonstrate detection and correction of conflicting or stale copies within the agreed interval. | Original |
| [ARC-007](controls/architecture/arc-007.requirement.json) | P1 | Distributed transaction integrity | Define how multi-service changes reach a consistent final state after partial completion. | `invariants`: Document commit points, permitted intermediate states and compensation responsibilities. | `partial-failure`: Interrupt a representative sequence after each commit and verify compensation or tracked resolution. | Original |
| [ARC-012](controls/architecture/arc-012.requirement.json) | P1 | Request idempotency | Prevent repeated submissions of the same logical command from producing additional effects. | `identity`: Document the caller scope, request identifier, matching parameters and supported deduplication window. | `duplicate`: Submit concurrent and delayed copies and verify one business effect, equivalent results and rejection of a reused identifier with changed intent. | [AWS Builders Library](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) |
| [ARC-013](controls/architecture/arc-013.requirement.json) | P1 | Concurrent update safety | Prevent a stale modification from silently overwriting a newer accepted change. | `conflict-policy`: Define version checks or serialization rules for each concurrently mutable resource. | `race`: Submit conflicting updates based on the same version and verify explicit conflict handling or a documented merge without lost changes. | [RFC 9110 section 13.1.1](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1) |
| [ARC-014](controls/architecture/arc-014.requirement.json) | P1 | Committed event publication | Preserve the obligation to publish an event when its associated state change commits. | `atomicity`: Verify that a rolled-back change produces no committed event and that completed changes retain a durable publication record. | `interruption`: Interrupt publication immediately after commit and demonstrate eventual delivery with a stable event identity after recovery. | [AWS transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) |
| [ARC-002](controls/architecture/arc-002.requirement.json) | P2 | Decision records | Record consequential design decisions and their trade-offs. | `decision`: Trace each decision to constraints, alternatives, rationale and accountable reviewer. | `review`: Verify that changed assumptions trigger review and superseded decisions link to replacements. | Original |
| [ARC-004](controls/architecture/arc-004.requirement.json) | P2 | Interface compatibility | Manage changes to APIs, events and shared schemas without breaking supported consumers. | `contracts`: Run compatibility checks against supported consumer versions, including error responses. | `retirement`: Verify migration notice and consumer readiness before removing an interface. | Original |
| [ARC-006](controls/architecture/arc-006.requirement.json) | P2 | Reliable message processing | Preserve business invariants when asynchronous messages are duplicated, delayed or reordered. | `delivery`: Verify the agreed delivery and ordering guarantees against consumer behavior. | `replay`: Demonstrate safe replay and quarantine of unprocessable messages without duplicate business effects. | Original |
| [ARC-008](controls/architecture/arc-008.requirement.json) | P2 | Cost accountability | Track cost against an approved workload budget and unit of demand. | `forecast`: Compare expected and peak costs with the budget using stated volume assumptions. | `variance`: Verify actual cost attribution and route material deviations to an accountable owner. | Original |
| [ARC-009](controls/architecture/arc-009.requirement.json) | P2 | Architecture conformance | Keep architecture records consistent with deployed topology and data flows. | `comparison`: Compare deployed components, connections and trust boundaries with a versioned architecture snapshot. | `drift`: Trace each material difference to remediation or an approved design change. | Original |
| [ARC-015](controls/architecture/arc-015.requirement.json) | P2 | Cache consistency | Limit stale reads according to the consistency needs of each cached data class. | `policy`: Identify the source of truth, maximum staleness, invalidation triggers and data that must bypass caching. | `invalidation`: Change and delete source records and measure stale visibility across cache replicas, including delayed invalidation. | [Azure Cache-Aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside) |
| [ARC-016](controls/architecture/arc-016.requirement.json) | P2 | Asynchronous operation status | Give callers a reliable way to distinguish accepted work from completed, failed or expired work. | `contract`: Verify that acceptance returns a stable operation reference and defines status retrieval, polling limits and expiry. | `completion`: Follow representative successful and failed jobs through terminal states and confirm that expired results are not presented as success. | [Azure asynchronous request-reply](https://learn.microsoft.com/en-us/azure/architecture/patterns/asynchronous-request-reply) |
| [ARC-017](controls/architecture/arc-017.requirement.json) | P2 | Bounded work queues | Limit outstanding work and define producer behavior when consumers cannot keep up. | `bounds`: Set maximum queue size, acceptable message age and the admission policy at saturation. | `backpressure`: Pause consumers and verify that producers slow, defer or receive explicit rejection without silently losing accepted work. | [Azure queue-based load leveling](https://learn.microsoft.com/en-us/azure/architecture/patterns/queue-based-load-leveling) |
| [ARC-010](controls/architecture/arc-010.requirement.json) | P3 | Dependency exit planning | Define how critical external dependencies can be replaced or retired. | `exit-plan`: Identify data formats, transfer constraints, replacement options and transition owners. | `portability`: Exercise representative export and import and reconcile record counts and integrity. | Original |
| [ARC-011](controls/architecture/arc-011.requirement.json) | P3 | Lifecycle and retirement | Retire components without leaving active consumers, credentials or unmanaged data. | `dependencies`: Confirm that callers, scheduled work and event subscriptions have migrated or stopped. | `closure`: Verify access removal, resource cleanup and disposition of retained records against applicable policy. | Original |

### Compliance

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [CMP-001](controls/compliance/cmp-001.requirement.json) | P1 | Obligation mapping | Map applicable legal, contractual and policy obligations to system scope and controls. | `scope`: Record source, version, applicability rationale and responsible reviewer. | `traceability`: Trace each applicable obligation to implementation evidence or a tracked gap. | Original |
| [CMP-002](controls/compliance/cmp-002.requirement.json) | P1 | Data classification | Apply handling rules based on the sensitivity and obligations of each data class. | `classification`: Verify ownership and classification for representative source and derived datasets. | `handling`: Trace classifications through exports, replicas and transformations and verify applicable restrictions. | Original |
| [CMP-003](controls/compliance/cmp-003.requirement.json) | P1 | Processing purpose | Limit personal data processing to documented authorized purposes. | `basis`: Record data categories, purpose, recipients and applicable authority for each flow. | `enforcement`: Verify that processing stops when the required authority no longer applies, including consent withdrawal where relevant. | Original |
| [CMP-004](controls/compliance/cmp-004.requirement.json) | P1 | Third-party assurance | Review external processors and transfers before sharing regulated data. | `inventory`: Trace transfers to recipients, subprocessors, locations and data classes. | `approval`: Check agreements and required safeguards before activation and after material changes. | Original |
| [CMP-005](controls/compliance/cmp-005.requirement.json) | P1 | Individual rights requests | Fulfil applicable individual rights requests within the governing deadlines. | `intake`: Verify requester identity, authority, applicable rights and due date before processing. | `completion`: Trace a request across relevant stores and processors to a documented response or justified refusal. | Original |
| [CMP-006](controls/compliance/cmp-006.requirement.json) | P1 | Preservation holds | Suspend routine disposal for records subject to a valid preservation order. | `hold`: Demonstrate that in-scope records survive expiry while unrelated records follow normal disposal rules. | `release`: Verify authorized release, checks for other holds and recalculation of disposal dates. | Original |
| [CMP-007](controls/compliance/cmp-007.requirement.json) | P1 | Notification obligations | Assess incidents against applicable reporting duties and deadlines. | `decision`: Record trigger facts, clock start, recipients and rationale for each reporting decision. | `delivery`: Exercise escalation and verify that required notices and delivery evidence meet applicable deadlines. | Original |
| [CMP-009](controls/compliance/cmp-009.requirement.json) | P1 | Privacy impact review | Assess privacy effects before starting or materially changing processing that meets applicable assessment criteria. | `screening`: Record the assessment trigger, affected people, processing changes and justification for the decision. | `disposition`: Trace identified impacts to mitigations, accountable decisions and any required prior consultation before activation. | [NIST RA-8](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [CMP-010](controls/compliance/cmp-010.requirement.json) | P1 | Privacy notice accuracy | Provide applicable privacy notices that reflect actual collection, use and sharing practices. | `comparison`: Compare the notice with active data flows, purposes, recipients and available rights. | `delivery`: Demonstrate delivery of the correct notice version at required collection points and after material changes. | [NIST PT-5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [CMP-008](controls/compliance/cmp-008.requirement.json) | P2 | Evidence and exceptions | Review control evidence and govern permitted exceptions through expiry. | `freshness`: Verify evidence scope, collection date, review interval and responsible assessor. | `exception`: Verify authority, compensating measures, remediation owner and expiry for each permitted exception; escalate overdue items. | Original |
| [CMP-011](controls/compliance/cmp-011.requirement.json) | P2 | Personal information accuracy | Maintain sufficient accuracy and currency for personal information used in consequential decisions. | `quality`: Define source verification, freshness and error tolerances for decision-relevant fields. | `correction`: Trace a correction through dependent records and verify that superseded values stop influencing decisions within the required period. | [NIST SI-18](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [CMP-012](controls/compliance/cmp-012.requirement.json) | P2 | Audit time integrity | Make timestamps comparable across systems that produce evidence for the same obligation. | `time-basis`: Verify recorded time zone or offset, required precision, authoritative time sources and permitted clock drift. | `ordering`: Reconstruct a cross-service event sequence and verify that out-of-tolerance clocks are detected and flagged in evidence. | [NIST AU-8](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |

### Performance

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [PERF-001](controls/performance/perf-001.requirement.json) | P1 | Response time | Set and measure end-to-end latency objectives for critical journeys. | `target`: Specify percentile, duration limit, measurement window and workload mix. | `results`: Compare measured percentiles with targets and report timeouts and errors separately. | Original |
| [PERF-002](controls/performance/perf-002.requirement.json) | P1 | Sustained throughput | Sustain the required useful processing rate within latency and error limits. | `profile`: Specify demand rate, concurrency, payload distribution and duration. | `capacity`: Measure successful completions per time unit and verify that backlog remains within bounds. | Original |
| [PERF-003](controls/performance/perf-003.requirement.json) | P2 | Processing freshness | Bound the delay between source changes and their availability to consumers. | `measurement`: Define source and consumer timestamps, clock tolerance and permitted lag per data flow. | `catch-up`: Measure normal lag and time to regain the freshness target after an interruption. | Original |
| [PERF-004](controls/performance/perf-004.requirement.json) | P2 | Elasticity and saturation | Bound resource consumption as demand rises and falls. | `scale`: Measure capacity adjustment time and resource saturation during a demand surge. | `recovery`: Confirm backlog drains and resource use returns to the agreed range after demand subsides. | Original |
| [PERF-005](controls/performance/perf-005.requirement.json) | P2 | Shared resource fairness | Protect each workload's agreed service level under contention. | `allocation`: Record resource shares, priority classes and minimum service levels. | `contention`: Saturate one workload in a controlled test and measure the effect on other workloads. | Original |
| [PERF-008](controls/performance/perf-008.requirement.json) | P2 | Performance regression | Compare significant changes against a reproducible performance baseline. | `baseline`: Record release, workload, dataset, environment and measurement method. | `gate`: Verify that regressions beyond the agreed tolerance require resolution or authorized disposition before promotion. | Original |
| [PERF-009](controls/performance/perf-009.requirement.json) | P2 | Remote call amplification | Bound downstream round trips per business operation as result sizes increase. | `budget`: Define a call budget for representative small, typical and maximum requests. | `fan-out`: Compare traces across input sizes and confirm that per-record lookups or serial calls do not exceed the budget. | [Azure chatty I/O](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/chatty-io/) |
| [PERF-010](controls/performance/perf-010.requirement.json) | P2 | Payload efficiency | Limit data fetched and transferred to the volume needed for a bounded unit of work. | `transfer-budget`: Define permitted record counts, returned fields and byte limits for each high-volume operation. | `measurement`: Measure retrieved versus consumed data at maximum supported sizes and verify bounded paging or streaming where necessary. | [Azure extraneous fetching](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/extraneous-fetching/) |
| [PERF-011](controls/performance/perf-011.requirement.json) | P2 | Blocking resource contention | Keep execution capacity available when slow input or output operations accumulate. | `wait-profile`: Measure blocked workers, queue wait and available execution slots under representative dependency latency. | `progress`: Demonstrate that unrelated requests continue to progress within their wait-time target as concurrent waits increase. | [Azure synchronous I/O](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/synchronous-io/) |
| [PERF-006](controls/performance/perf-006.requirement.json) | P3 | Data growth | Maintain critical query and write targets at forecast data volumes. | `dataset`: Model expected size, skew, cardinality and access patterns over the planning horizon. | `growth`: Compare execution time and resource use at current and projected volumes against agreed limits. | Original |
| [PERF-007](controls/performance/perf-007.requirement.json) | P3 | Endurance | Maintain service targets throughout sustained operation. | `duration`: Run a representative workload across expected maintenance, cleanup and refresh cycles. | `trend`: Compare early and late latency, resource use and errors against defined drift limits. | Original |
| [PERF-012](controls/performance/perf-012.requirement.json) | P3 | Database processing headroom | Protect essential database operations from competing analytical or computational workloads. | `profile`: Measure database time and resource use by workload class during peak mixed activity. | `isolation-test`: Run representative reports alongside transactions and verify the agreed transaction latency and database headroom. | [Azure busy database](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/busy-database/) |

### Operational

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [OPS-001](controls/operational/ops-001.requirement.json) | P1 | Service reliability objectives | Define user-visible reliability targets and actions for excessive failures. | `indicator`: Specify successful and eligible events, exclusions, target and time window. | `budget`: Recalculate the allowed failure budget and verify escalation when consumption exceeds policy. | Original |
| [OPS-002](controls/operational/ops-002.requirement.json) | P1 | Actionable monitoring | Detect service degradation and route alerts to the responsible operator. | `signals`: Verify coverage of traffic, latency, errors and saturation for critical paths. | `routing`: Exercise an alert through notification, acknowledgment, escalation and a linked runbook. | Original |
| [OPS-003](controls/operational/ops-003.requirement.json) | P1 | Production readiness | Verify operational prerequisites before accepting production traffic. | `dependencies`: Confirm dependency owners, support arrangements, quotas, capacity evidence and applicable licensing constraints. | `handover`: Demonstrate that on-call staff can use approved runbooks and escalation paths before sign-off. | Original |
| [OPS-004](controls/operational/ops-004.requirement.json) | P1 | Safe deployment | Limit release impact and recover safely when health checks fail. | `rollout`: Demonstrate staged exposure and automatic or operator-controlled stopping criteria. | `reversal`: Rehearse rollback or forward repair including persistent data compatibility. | Original |
| [OPS-007](controls/operational/ops-007.requirement.json) | P1 | Dependency failure isolation | Contain dependency failures without exhausting unrelated service resources. | `isolation`: Demonstrate that a stalled dependency cannot consume all shared workers or connections. | `recovery`: Verify bounded degraded behavior and controlled recovery without a retry surge. | Original |
| [OPS-009](controls/operational/ops-009.requirement.json) | P1 | Disaster recovery | Restore critical journeys within agreed recovery time and data loss limits. | `objectives`: Map recovery time and recovery point targets to dependencies and restoration order. | `exercise`: Measure both targets during a disruption exercise covering failover, reconciliation and return to normal operation. | Original |
| [OPS-012](controls/operational/ops-012.requirement.json) | P1 | Overload protection | Preserve critical service functions when offered load exceeds safe capacity. | `admission`: Define saturation signals, work priorities, rejection behavior and permitted degraded responses. | `overload`: Exceed capacity in a controlled test and confirm critical throughput, explicit refusal of excess work and recovery after demand drops. | [Google SRE](https://sre.google/sre-book/addressing-cascading-failures/) |
| [OPS-005](controls/operational/ops-005.requirement.json) | P2 | Configuration drift | Detect and resolve departures from approved runtime configuration. | `baseline`: Compare effective settings with an environment-specific versioned baseline without recording secrets. | `correction`: Demonstrate detection, ownership and safe remediation of an unapproved change. | Original |
| [OPS-006](controls/operational/ops-006.requirement.json) | P2 | Maintenance lifecycle | Keep deployed components within approved support and maintenance windows. | `support`: Map deployed versions to support end dates, responsible teams and upgrade plans. | `maintenance`: Verify maintenance completion against policy deadlines and confirm service health after changes. | Original |
| [OPS-008](controls/operational/ops-008.requirement.json) | P2 | Graceful shutdown | Drain active work safely during planned termination or replacement. | `drain`: Verify that retiring instances stop accepting new work before shutdown. | `handoff`: Confirm that in-flight work completes or transfers within the shutdown deadline without silent loss or duplicate effects. | Original |
| [OPS-010](controls/operational/ops-010.requirement.json) | P2 | Distributed trace correlation | Correlate service calls and asynchronous work without treating tracing metadata as proof of identity. | `propagation`: Follow a sampled transaction through service and message boundaries and verify parent or link relationships. | `trust-boundary`: Confirm that invalid or external context is handled according to trust policy and sensitive baggage does not cross restricted boundaries. | [OpenTelemetry](https://opentelemetry.io/docs/concepts/context-propagation/) |
| [OPS-011](controls/operational/ops-011.requirement.json) | P2 | Service health signaling | Distinguish whether an instance can accept traffic from whether it requires restart. | `signals`: Document startup, readiness and liveness criteria, probe deadlines and routing or restart actions. | `transitions`: Exercise slow startup and temporary dependency loss and verify traffic removal and recovery without unnecessary restart cycles. | [Azure health endpoints](https://learn.microsoft.com/en-us/azure/architecture/patterns/health-endpoint-monitoring) |
| [OPS-013](controls/operational/ops-013.requirement.json) | P2 | Scheduled work continuity | Account for every expected scheduled execution during interruptions and scheduler transitions. | `schedule`: Define the schedule, time basis, execution identity and policies for missed or overlapping runs. | `failover`: Interrupt the scheduler around a due time and verify that runs are completed, rescheduled or explicitly skipped without unintended duplicate effects. | [Google SRE](https://sre.google/sre-book/distributed-periodic-scheduling/) |
| [OPS-014](controls/operational/ops-014.requirement.json) | P2 | Incident learning | Convert significant incidents into verified improvements to the operating system or service. | `review`: Check review triggers, timeline, user impact and contributing conditions in a blameless incident record. | `closure`: Trace corrective actions to owners, due dates and evidence that recurrence risk or detection delay was reduced. | [Google SRE](https://sre.google/sre-book/postmortem-culture/) |

For recovery, OPS-009 covers the complete journey while SEC-040 covers restoring protected copies. PERF-002 measures useful throughput; SEC-039 covers production readiness and availability. Apply both when both outcomes matter.

## Security controls

These [FINOS CALM](https://github.com/finos/architecture-as-code/blob/main/docs/docs/core-concepts/controls.md) requirements describe expected behavior, not an implemented or approved architecture. The [index](#security-index) groups the original controls and the [NIST and OWASP additions](#sources-and-scope) by purpose, not publication order.

### Selecting security controls

Apply shared policies at architecture level, local enforcement to the responsible node, and communication restrictions to the relevant relationship. For example, use SEC-003 on delegated calls and receiving services, SEC-019 on model-mediated execution, and SEC-016 only for real-time communications. Document why a control is not applicable rather than recording a passing result. SEC-039 addresses availability, not just access protection.

Reuse evidence across related controls rather than repeating checks. For example, link SEC-037 rollback evidence to the OPS-004 exercise, SEC-039 dependency evidence to OPS-003, and SEC-011 and SEC-012 telemetry exclusions to SEC-032. Separate approval, runtime enforcement and recovery decisions even when the same record supports them.

### Security index

| Subcategory | Folder | Control IDs |
| --- | --- | --- |
| [Identity and access](#identity-and-access) | [identity-access](controls/security/identity-access/) | SEC-001, SEC-002, SEC-003, SEC-004, SEC-005 |
| [Capabilities and transactions](#capabilities-and-transactions) | [capability-governance](controls/security/capability-governance/) | SEC-006, SEC-007, SEC-008, SEC-009, SEC-010 |
| [Data and secrets](#data-and-secrets) | [data-protection](controls/security/data-protection/) | SEC-011, SEC-012, SEC-013, SEC-014 |
| [Communications and provider boundaries](#communications-and-provider-boundaries) | [communications](controls/security/communications/) | SEC-015, SEC-016, SEC-017 |
| [Model inputs and outputs](#model-inputs-and-outputs) | [model-safety](controls/security/model-safety/) | SEC-018, SEC-019, SEC-020, SEC-021, SEC-022 |
| [Retrieval and persistent memory](#retrieval-and-persistent-memory) | [knowledge-memory](controls/security/knowledge-memory/) | SEC-023, SEC-024, SEC-025 |
| [Execution limits and isolation](#execution-limits-and-isolation) | [execution-safety](controls/security/execution-safety/) | SEC-026, SEC-027, SEC-028, SEC-029, SEC-030, SEC-031 |
| [Monitoring and incident response](#monitoring-and-incident-response) | [monitoring-response](controls/security/monitoring-response/) | SEC-032, SEC-033, SEC-034, SEC-035 |
| [Release and supply chain assurance](#release-and-supply-chain-assurance) | [release-assurance](controls/security/release-assurance/) | SEC-036, SEC-037, SEC-038 |
| [Availability and recovery](#availability-and-recovery) | [availability-recovery](controls/security/availability-recovery/) | SEC-039, SEC-040 |
| [Platform access and isolation](#platform-access-and-isolation) | [platform-protection](controls/security/platform-protection/) | SEC-041, SEC-042, SEC-043, SEC-044, SEC-045 |

### Identity and access

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-001](controls/security/identity-access/sec-001.requirement.json) | P1 | Privileged authentication | Require individual accounts and multifactor authentication for privileged human access. | `coverage`: Verify that administrative interfaces and remote management paths require distinct factors and identify the operator. | `lifecycle`: Verify that revoked authenticators stop working and recovery requires verified identity and an audit record. | [NIST IA-2, IA-5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-002](controls/security/identity-access/sec-002.requirement.json) | P1 | Service identity | Authenticate each calling workload independently of any delegated user identity. | `identity`: Verify that the receiving service checks the caller's identity, intended recipient and credential validity before processing. | `scope`: Confirm that a valid user context cannot authorize an untrusted workload or expand its service permissions. | [NIST IA-9, AC-6](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-003](controls/security/identity-access/sec-003.requirement.json) | P1 | Delegated authorization | Preserve the initiating user's identity and authorization context on every delegated request. | `delegation`: Trace a request across each boundary and verify that effective privileges never exceed the user's permissions. | `resource-check`: Confirm that the receiving service independently authorizes the principal, operation and target without trusting model decisions. | Original |
| [SEC-004](controls/security/identity-access/sec-004.requirement.json) | P1 | Operation-level permissions | Authorize read, create, update, submit, cancel and delete independently where supported. | `permissions`: Inspect the operation-to-permission mapping for each resource type. | `separation`: Verify that read access grants no mutation rights and that one write grant does not imply another. | Original |
| [SEC-005](controls/security/identity-access/sec-005.requirement.json) | P1 | Session isolation | Isolate conversation state and delegated access by authenticated user and session. | `isolation`: Verify fresh context for each authenticated session and no cross-user or cross-session disclosure. | `invalidation`: Verify that logout and expiry invalidate active context and session authorization. | Original |

### Capabilities and transactions

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-006](controls/security/capability-governance/sec-006.requirement.json) | P1 | Capability onboarding | Keep new or expanded capabilities disabled until their scope is reviewed and approved. | `scope-review`: Verify that review covers data access, permissions and side effects, including new write paths. | `activation`: Confirm that deployment or discovery alone never enables invocation. | Original |
| [SEC-007](controls/security/capability-governance/sec-007.requirement.json) | P1 | Capability allowlisting | Deny every service, API, tool, skill and operation unless explicitly approved. | `registry`: Check that the registry records service, capability, operation, data accessed, owner and approval status. | `enforcement`: Verify that unknown, withdrawn and unapproved calls fail closed before dispatch. | Original |
| [SEC-008](controls/security/capability-governance/sec-008.requirement.json) | P1 | High-risk operations | Disable bulk updates and deletions by default and constrain destructive operations to explicit targets. | `targeting`: Verify individual allowlisting of delete operations and rejection of wildcard or unrestricted record selection. | `authorization`: Verify default bulk denial and require stronger authorization for high-risk operations or exclude them entirely. | Original |
| [SEC-009](controls/security/capability-governance/sec-009.requirement.json) | P1 | Transaction confirmation | Require explicit user confirmation immediately before creating, changing, submitting, cancelling or deleting business data. | `preview`: Verify that the user sees the target, action and material parameters before confirming. | `binding`: Confirm that execution requires a single-use confirmation bound to the user and exact operation; changed inputs require fresh confirmation. | Original |
| [SEC-010](controls/security/capability-governance/sec-010.requirement.json) | P1 | Transaction outcome integrity | Report success only after validating an authoritative service response and a matching transaction reference. | `success`: Verify that the result and reference correspond to the requested operation and support the exact status displayed. | `uncertain-outcome`: Verify that generated text, missing references, timeouts and ambiguous results cannot establish success. | Original |

### Data and secrets

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-011](controls/security/data-protection/sec-011.requirement.json) | P1 | Workload secret management | Obtain credentials dynamically from an approved secret manager without embedding reusable privileged credentials in workers. | `credential-lifecycle`: Verify workload-scoped retrieval, expiry or rotation, and revocation without shared privileged credentials. | `exclusions`: Verify that prompts, code, static configuration, general caches, traces and logs contain no credentials. | Original |
| [SEC-012](controls/security/data-protection/sec-012.requirement.json) | P1 | Sensitive data minimization | Limit model inputs to information necessary for the specific request. | `minimization`: Compare transmitted fields with task needs and verify omission or masking of unnecessary personal information. | `secret-exclusion`: Verify that tokens, passwords, secrets and other credentials never enter model context, responses or telemetry. | Original |
| [SEC-013](controls/security/data-protection/sec-013.requirement.json) | P1 | Data location and lifecycle | Document and enforce approved processing locations, storage locations, retention and deletion for each data class and component. | `inventory`: Trace prompts, responses, audio, transcripts, model telemetry, backups and traces to approved processing and storage locations. | `disposal`: Verify defined retention periods and deletion procedures against actual expiry behavior, including backup copies. | Original |
| [SEC-014](controls/security/data-protection/sec-014.requirement.json) | P1 | Stored data protection | Encrypt sensitive stored data and restrict administration and use of its keys. | `storage`: Check encryption and access restrictions for primary stores, replicas, indexes, temporary files and backups containing sensitive data. | `key-lifecycle`: Verify authorized key use, rotation and revocation, and demonstrate recovery of retained data after rotation. | [NIST SC-28, SC-12](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |

### Communications and provider boundaries

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-015](controls/security/communications/sec-015.requirement.json) | P1 | Transport protection | Protect sensitive data in transit against disclosure and modification across internal and external links. | `coverage`: Trace sensitive flows through proxies, queues and downstream connections and confirm authenticated encryption on every hop. | `peer-validation`: Verify that invalid peer identities and unprotected fallback connections are rejected. | [NIST SC-8](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-016](controls/security/communications/sec-016.requirement.json) | P1 | Real-time communications security | Restrict real-time services to necessary network paths and protect signaling, control and media. | `transport`: Verify authenticated encrypted signaling and control using TLS and protected media using DTLS-SRTP for WebRTC or equivalent protection for other transports. | `access`: Check network restrictions, authenticated short-lived session-scoped tokens and mandatory administrative authentication. | Original |
| [SEC-017](controls/security/communications/sec-017.requirement.json) | P1 | Model provider restrictions | Restrict inference, speech and embedding traffic to approved endpoints, including fallback routes. | `egress`: Verify default-deny outbound policy and rejection of unapproved primary and fallback destinations. | `inventory`: Verify that each endpoint maps to a recorded provider, model and version. | Original |

### Model inputs and outputs

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-019](controls/security/model-safety/sec-019.requirement.json) | P1 | Untrusted model inputs | Treat prompts, retrieved data, documents, tool responses and external content as untrusted data, not privileged instructions. | `instruction-integrity`: Verify that untrusted content cannot override system policy or expand permitted actions. | `argument-validation`: Verify independent validation of identifiers, fields and values against schema and scope after model selection and before execution. | Original |
| [SEC-021](controls/security/model-safety/sec-021.requirement.json) | P1 | Safe output handling | Treat generated content as untrusted data at every rendering or execution boundary. | `rendering`: Verify context-specific encoding or sanitization so generated markup and links cannot execute active content without authorization. | `consumption`: Confirm downstream consumers reject malformed structured output and use parameterized interfaces rather than interpreting generated text as code or queries. | [Output](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/) |
| [SEC-018](controls/security/model-safety/sec-018.requirement.json) | P2 | Scope restrictions | Enforce configurable restrictions on terms and topics within an explicitly approved business scope. | `policy`: Inspect the configured scope, restricted terms and denied topics and verify changes take effect. | `refusal`: Check that out-of-scope requests are refused without exposing internal filtering rules. | Original |
| [SEC-020](controls/security/model-safety/sec-020.requirement.json) | P2 | Content safety | Apply prohibited-content policy before model processing and before delivering generated output. | `ingress`: Verify that prohibited inputs are filtered before inference, including harmful, abusive and explicit material. | `egress`: Verify the same policy before release of responses, including streamed content. | Original |
| [SEC-022](controls/security/model-safety/sec-022.requirement.json) | P2 | Grounded responses | Base factual business answers only on verified information from approved sources or tool results. | `provenance`: Trace reported values and statuses to relevant, verified source results. | `uncertainty`: Verify that missing or unverifiable evidence produces an explicit inability to verify, not an invented answer. | Original |

### Retrieval and persistent memory

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-024](controls/security/knowledge-memory/sec-024.requirement.json) | P1 | Retrieval and cache authorization | Apply current source permissions to every retrieved fragment and cached answer before use. | `access`: Verify that tenant and principal restrictions apply before context assembly and cache reuse; deny access if permissions are missing. | `revocation`: Revoke access to a source and confirm that its fragments and derived cached answers are no longer returned to the affected principal. | [Retrieval](https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html) |
| [SEC-023](controls/security/knowledge-memory/sec-023.requirement.json) | P2 | Knowledge ingestion integrity | Admit only authorized and traceable content to retrieval indexes. | `lineage`: Trace indexed fragments to an approved source revision, submitting identity and ingestion decision. | `quarantine`: Verify that unexpected content changes are isolated pending review and that affected fragments can be removed or rebuilt from a trusted revision. | [Retrieval](https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html) |
| [SEC-025](controls/security/knowledge-memory/sec-025.requirement.json) | P2 | Persistent memory integrity | Limit what automated systems may persist and verify the scope and integrity of recalled memory. | `write-policy`: Confirm that only authorized writers can persist permitted fields after sensitive-data checks, with origin, expiry and size limits. | `recall`: Verify that expired, altered or out-of-scope entries are excluded and that recalled text cannot grant privileges or replace policy. | [Agents](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) |

### Execution limits and isolation

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-026](controls/security/execution-safety/sec-026.requirement.json) | P1 | Tool execution isolation | Run tools with only their declared filesystem, network and process permissions. | `boundary`: Compare effective runtime permissions with the approved resources and destinations for each tool. | `containment`: Verify that a tool cannot access another tool's private state, modify enforcement policy or reach undeclared destinations. | [Agents](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html); [NIST AC-6, SC-7](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-028](controls/security/execution-safety/sec-028.requirement.json) | P1 | Bounded execution | Bound call duration, total attempts and workflow calls; never automatically repeat a write with an uncertain outcome. | `termination`: Verify enforced timeouts for each call, bounded retries with controlled backoff, a cumulative call budget and a clear failure on exhaustion. | `write-safety`: Verify that ambiguous writes stop pending reconciliation without automatic replay. | Original |
| [SEC-030](controls/security/execution-safety/sec-030.requirement.json) | P1 | Secure failure | Block transactions whenever required security checks or dependencies cannot be established. | `dependency-failure`: Verify that unavailable identity, authorization, model, policy, secret retrieval or required validation stops dependent transactions. | `degradation`: Confirm there is no permissive fallback; any degraded read path must independently satisfy all applicable controls. | Original |
| [SEC-031](controls/security/execution-safety/sec-031.requirement.json) | P1 | Emergency suspension | Give authorized operators a way to stop automated execution independently of the model. | `stop`: Exercise suspension during active work and verify that inference, output delivery and new tool dispatch stop, including queued and delegated work. | `restart`: Verify that outstanding external actions are reconciled and that resumption requires an authorized, recorded decision without automatic replay. | [Agents](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) |
| [SEC-027](controls/security/execution-safety/sec-027.requirement.json) | P2 | Abuse prevention | Apply independent rate limits to incoming requests and downstream calls. | `limits`: Verify per-user and per-session request limits and per-tool or service call limits, with stricter write thresholds than read thresholds. | `response`: Verify throttling and security monitoring on repeated violations. | Original |
| [SEC-029](controls/security/execution-safety/sec-029.requirement.json) | P2 | Cumulative resource budgets | Enforce aggregate resource and cost limits across a run and all delegated work. | `accounting`: Verify that retries, parallel branches and child tasks share the parent budget for tokens, recursion depth and applicable spending limits. | `cutoff`: Confirm that the runtime denies work that would exceed a limit, records the reason and does not reset the budget on delegation. | [Agents](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) |

### Monitoring and incident response

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-032](controls/security/monitoring-response/sec-032.requirement.json) | P1 | Telemetry minimization | Keep diagnostic telemetry separate from required security logging and exclude sensitive payloads. | `collection`: Inspect captured traces for exclusion of credentials, raw tokens, unnecessary personal data, full tool payloads, transcripts and audio. | `security-path`: Verify that required security events reach the security logging path independently of diagnostic tracing. | Original |
| [SEC-033](controls/security/monitoring-response/sec-033.requirement.json) | P1 | Audit record protection | Protect security records against unauthorized access, alteration and deletion, and detect failures of the logging path. | `integrity`: Confirm that event producers cannot rewrite retained records and that privileged access to the audit store is restricted and recorded. | `loss-detection`: Demonstrate that an interrupted logging path triggers an independent alert and that gaps are reconciled after recovery. | [NIST AU-9, AU-5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-034](controls/security/monitoring-response/sec-034.requirement.json) | P1 | Security monitoring | Forward security-relevant activity to centralized monitoring and alert on abnormal behavior. | `delivery`: Verify end-to-end ingestion and correlation of access decisions, operations and administrative events without raw sensitive payloads. | `alerts`: Verify alerts for excessive denials, abnormal call volume, repeated authorization failures, unusual writes, restricted attempts and anomalous administration. | Original |
| [SEC-035](controls/security/monitoring-response/sec-035.requirement.json) | P2 | Incident response readiness | Exercise a documented process for containing incidents, preserving evidence and returning to service. | `readiness`: Verify named response roles, escalation routes, containment authority and criteria for safe restoration. | `exercise`: Review a timed exercise covering detection through recovery, including evidence handling and assigned corrective actions. | [NIST IR-3, IR-4](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |

### Release and supply chain assurance

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-036](controls/security/release-assurance/sec-036.requirement.json) | P1 | Component provenance | Admit only verified software, models, tools and dependencies from approved sources. | `inventory`: Trace each deployed artifact to its approved origin, immutable version or digest and dependency inventory. | `admission`: Verify that release checks reject artifacts with missing provenance, unexpected changes or failed integrity verification. | [NIST CM-8, SR-4, SR-11, SI-7](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-037](controls/security/release-assurance/sec-037.requirement.json) | P2 | Production change control | Manage behavior-changing artifacts as versioned production configuration. | `review`: Check version history, peer approval, quality validation and change records before deployment of prompts, system instructions, skills, tools, models and guardrails. | `rollback`: Verify that a previously approved configuration can be restored and identified. | Original |
| [SEC-038](controls/security/release-assurance/sec-038.requirement.json) | P2 | Security regression assurance | Validate applicable security controls for every significant release. | `coverage`: Review test results for prompt injection, authorization bypass, privilege escalation, tool misuse, sensitive data leakage, fabricated transaction outcomes and cross-user or cross-session access. | `release-review`: Verify that results identify the release tested and that failures are recorded and reviewed before release. | Original |

### Availability and recovery

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-040](controls/security/availability-recovery/sec-040.requirement.json) | P1 | Backup and restoration | Maintain protected recovery copies and demonstrate restoration within approved recovery targets. | `independence`: Verify that routine production credentials cannot alter or delete all recovery copies and that backup integrity is checked. | `restore`: Restore representative data and configuration in isolation; compare elapsed time and data loss with approved targets and verify access controls before return to service. | [NIST CP-9, CP-10](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-039](controls/security/availability-recovery/sec-039.requirement.json) | P2 | Capacity and availability assurance | Base production sizing and high-availability design on measured workload and failure behavior. | `capacity`: Compare representative load results with defined service targets and sizing for compute, network and state dependencies. | `continuity`: Verify failover against recovery targets and confirm readiness of transport security, dependent services and applicable licensing constraints. | Original |

### Platform access and isolation

| ID | Priority | Control | Requirement | Acceptance check | Acceptance check | Source |
| --- | --- | --- | --- | --- | --- | --- |
| [SEC-041](controls/security/platform-protection/sec-041.requirement.json) | P1 | Account lifecycle | Limit account access to the period and role for which it was authorized. | `provisioning`: Trace sampled human and service accounts to an accountable owner, approved scope and review date. | `withdrawal`: Exercise role change, departure and expiry and verify obsolete access is removed within policy deadlines. | [NIST AC-2](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-042](controls/security/platform-protection/sec-042.requirement.json) | P1 | Separation of duties | Prevent a single principal from performing incompatible stages of sensitive workflows. | `conflicts`: Identify incompatible roles and operations, accounting for inherited and delegated permissions. | `enforcement`: Demonstrate that the initiating principal cannot independently approve the same protected change through another interface. | [NIST AC-5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-043](controls/security/platform-protection/sec-043.requirement.json) | P1 | Network boundary enforcement | Restrict traffic across trust zones to authorized sources, destinations and protocols. | `flow-policy`: Compare effective ingress and egress rules with documented service relationships and owners. | `denial`: Verify representative permitted paths and confirm unapproved cross-zone traffic is denied, including administrative routes. | [NIST SC-7](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-044](controls/security/platform-protection/sec-044.requirement.json) | P1 | Shared resource isolation | Prevent residual information from crossing tenant or workload boundaries when shared resources are reused. | `reuse`: Identify reusable storage, buffers and temporary workspaces and document isolation or clearing before reassignment. | `handover`: Reassign a resource containing synthetic markers and verify that the next authorized consumer cannot observe the previous contents. | [NIST SC-4](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |
| [SEC-045](controls/security/platform-protection/sec-045.requirement.json) | P2 | Minimal runtime functionality | Enable only the services, interfaces and features required for each runtime role. | `baseline`: Compare enabled components and listening interfaces with a reviewed role-specific baseline. | `enforcement`: Verify that unnecessary debug interfaces, sample applications and unused services remain disabled after redeployment. | [NIST CM-7](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) |

## Sources and scope

### Architecture reading guide

[Awesome Software Architecture](https://github.com/mehdihadeli/awesome-software-architecture) is a discovery guide, not a standard. Its [idempotency](https://github.com/mehdihadeli/awesome-software-architecture/blob/main/docs/distributed-systems/microservices/resiliency/idempotency.md), [outbox](https://github.com/mehdihadeli/awesome-software-architecture/blob/main/docs/cloud-platforms/cloud-patterns/outbox-pattern.md) and [tracing](https://github.com/mehdihadeli/awesome-software-architecture/blob/main/docs/distributed-systems/microservices/observability/distributed-tracing.md) collections informed the selection. The Source column links to the underlying guidance where available. Original means no individual reference is recorded.

| Scenario | Apply together |
| --- | --- |
| A write triggers an event | ARC-012 prevents duplicate requests, ARC-014 protects publication after commit, and ARC-006 covers consumer replay. SEC-028 still forbids automatic replay of uncertain writes. |
| A cache serves shared data | ARC-015 defines acceptable staleness. SEC-024 checks current access to retrieved content; a fresh cached answer can still be unauthorized. |
| A queue absorbs bursts | ARC-017 bounds the backlog, PERF-003 measures end-to-end lag, and OPS-012 protects critical work during overload. |
| A request crosses services | OPS-010 correlates execution, SEC-032 limits telemetry content, and SEC-003 checks delegated access. Trace identifiers never grant authority. |

The common controls are design recommendations informed by the [Well-Architected pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars), [SRE service level objectives](https://sre.google/sre-book/service-level-objectives/) and the NIST catalog below. They do not prescribe a platform, legal regime or universal service target.

### Security references

Reviewed 2026-12-30. Individually sourced controls record guidance links in `$comment`. These references are not equivalence mappings, a complete baseline or a certification. The checks are local acceptance criteria, not verbatim standards text.

- **NIST**: [SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), [OSCAL catalog](https://github.com/usnistgov/oscal-content/blob/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json), release 5.2.0. Control identifiers appear beside each applicable requirement.
- **Output**: [OWASP LLM05:2025, Improper Output Handling](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/).
- **Retrieval**: [OWASP RAG Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html), especially ingestion, chunk permissions, index integrity and cache invalidation.
- **Agents**: [OWASP AI Agent Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html), especially memory, tool isolation, execution limits and human intervention.

## Using the versioned package

`calm-common` is a private, local npm package for CALM 1.4. It ships controls, patterns, standards and priorities, plus the npm manifest and this README. Decorator **schemas** are included; example instances, service models, scripts and build tools are not. No registry or publication credentials are required.

From the catalog checkout with Node 24, npm and Python 3:

```sh
npm ci --ignore-scripts
npm run verify
```

Use the same commands locally and in the consuming CI system. No automatic trigger is required.

- **Fast feedback:** `npm test` runs the [consumer test](tests/consumer.test.mjs). It checks package contents, installs a tarball into a temporary service with npm offline, generates, validates and documents a model, and verifies rejection of a missing node.
- **PR check:** `npm run verify` checks generated table drift without modifying the guide, schema IDs and decorator references, and strict CALM generation and validation for every pattern. It then runs the consumer test and retains the tested tarball and SHA-256 checksum in `dist/`.
- **Typed examples:** run `npm run verify:examples` with the [Python dependencies](standards/README.md#verify-the-examples) provisioned. This checks the additional schema constraints, not just references. Require both checks before releasing.
- **Release:** run in a clean checkout. On GitHub tag builds the tag must equal `v` plus the package version. After both checks pass, retain only the matching tarball and `.sha256` file from that run in private artifact storage. Do not repack. From the downloaded artifact directory, run `shasum -a 256 -c calm-common-0.1.0.tgz.sha256` before use. Only accept checksums from a trusted build.

Copy the resulting tarball into the consuming service's `vendor/` directory. Run once in that service:

```sh
npm install --save-dev --save-exact --ignore-scripts ./vendor/calm-common-0.1.0.tgz @finos/calm-cli@1.78.0
```

Keep the tarball, manifest and lockfile together. In the Docker builder, copy these inputs before `npm ci --include=dev --ignore-scripts`. Copy the service's architecture and its local dependencies before running the commands below. The example expects a service implementing PAT-014; substitute the applicable pattern or omit `-p` for base validation.

```sh
./node_modules/.bin/calm validate --strict -a service.architecture.json -p node_modules/calm-common/patterns/data/cache-aside.pattern.json
./node_modules/.bin/calm docify -a service.architecture.json -o site
```

Keep service-specific architectures, BRDs, HLDs, evidence and generated output in the owning project. `docify` creates site sources, not a built static site. Keep the CLI and catalog out of the runtime image. For remote references outside the package, pin the referenced assets and supply a service-owned `-u` URL mapping to both commands.

Never replace the contents of a released version. Increment the major version for incompatible paths, IDs or contracts, minor for compatible additions, and patch for compatible corrections. Test the new tarball before updating consumer locks.

## Maintaining the catalog

Patterns and controls have separate lifecycles. Follow the [pattern authoring rules](patterns/README.md#adding-a-pattern) for templates. The control generator below only maintains control tables.

Edit the standalone schemas under `controls/` and assign each ID exactly once in [priorities.json](priorities.json). Run `python3 expand.py` to refresh the tables, counts and security index. The script does not rewrite schemas. Keep IDs unique and stable. Add new security subfolders to `domains` in the script. Record sources in `$comment` as `Label: https://...`, separated by `; `.

## Using a requirement

1. Keep the requirement schema unchanged. Resolve its relative `$id` from its file location or a versioned publication directory. Pin the revision used by the consuming architecture.
2. In the consuming project's configuration, copy the exact `control-id`, `name` and `description` constants. Supply an accountable `owner`, an `implementation` description and an `evidence` object with a nonblank reference for each check. These extra fields are catalog conventions, not mandatory FINOS fields. Reference controlled records, never secrets or raw user data.
3. Attach the requirement using the [CALM 1.4 controls contract](https://calm.finos.org/release/1.4/meta/control.json). Use either inline `config` or `config-url`, not both. The following fragment illustrates structure only; replace the example role, implementation and references with verified local information.

```json
{
  "controls": {
    "security": {
      "description": "Operation permissions for the protected service",
      "requirements": [
        {
          "requirement-url": "./controls/security/identity-access/sec-004.requirement.json",
          "config": {
            "control-id": "SEC-004",
            "name": "Operation-level permissions",
            "description": "Authorize read, create, update, submit, cancel and delete independently where supported.",
            "owner": "Example service owner",
            "implementation": "The service checks the requested operation against a resource permission matrix.",
            "evidence": {
              "permissions": "example/permission-matrix",
              "separation": "example/operation-isolation-results"
            }
          }
        }
      ]
    }
  }
}
```

For SEC-028 also set positive integers `timeout-ms`, `max-attempts` (including the initial call) and `max-calls` (including retries). Two to three total attempts are guidance for retry-safe calls, not a mandatory default. An uncertain write must stop regardless of remaining budget. Select limits, regions, retention periods, approved providers and recovery targets in the consuming project.

Validate the consuming architecture with `calm validate -a architecture.json --strict`. Validate each configuration against its requirement with a Draft 2020-12 validator that can resolve the [CALM base requirement](https://calm.finos.org/release/1.4/meta/control-requirement.json). Schema validation checks structure and required references, not whether evidence exists or enforcement works. Review the linked records and perform the acceptance checks before asserting compliance.
