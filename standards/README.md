# CALM standards

Standards describe the shape of information, not whether a system behaves correctly. This catalog offers component standards and [decorator standards](../decorators/README.md). They are **local, opt-in profiles** based on [FINOS Standards](https://calm.finos.org/core-concepts/standards/) and [FINOS Decorators](https://calm.finos.org/core-concepts/decorators/), not FINOS mandates. Select by applicability rather than priority. Related [controls](../controls/README.md) supply the review priority and evidence checks.

## Component catalog

Each Draft 2020-12 schema extends the CALM 1.4 node or relationship with one required object. Examples STD-001 to STD-010 are in the [cache-aside architecture](../decorators/examples/cache-aside.architecture.json) (PAT-014); STD-011 and STD-012 are in the [retrieval architecture](../decorators/examples/retrieval-augmented-generation.architecture.json) (PAT-024), which also shows attached controls. The values are samples, not prescribed targets.

| ID and standard | Apply to | Example ID | Related control |
| --- | --- | --- | --- |
| [STD-001 Ownership](architecture/ownership.standard.json) | Node: team and capability | `application` | [ARC-003](../controls/architecture/arc-003.requirement.json) |
| [STD-002 Contract](architecture/contract.standard.json) | Relationship: contract reference, version and compatibility | `application-to-origin` | [ARC-004](../controls/architecture/arc-004.requirement.json) |
| [STD-003 Classification](compliance/classification.standard.json) | Node: data class and handling policy | `origin` | [CMP-002](../controls/compliance/cmp-002.requirement.json) |
| [STD-004 Processing purpose](compliance/processing-purpose.standard.json) | Relationship: authority, purpose and categories | `application-to-origin` | [CMP-003](../controls/compliance/cmp-003.requirement.json) |
| [STD-005 Latency budget](performance/latency-budget.standard.json) | Relationship: percentile, milliseconds and window | `application-to-origin` | [PERF-001](../controls/performance/perf-001.requirement.json) |
| [STD-006 Capacity target](performance/capacity-target.standard.json) | Node: workload, rate, concurrency and duration | `application` | [PERF-002](../controls/performance/perf-002.requirement.json) |
| [STD-007 Availability objective](operational/availability-objective.standard.json) | Node: indicator, success percentage and period | `application` | [OPS-001](../controls/operational/ops-001.requirement.json) |
| [STD-008 Recovery objective](operational/recovery-objective.standard.json) | Node: recovery time and recovery point in minutes | `origin` | [OPS-009](../controls/operational/ops-009.requirement.json) |
| [STD-009 Workload identity](security/workload-identity.standard.json) | Node: principal, issuer and policy references | `application` | [SEC-002](../controls/security/identity-access/sec-002.requirement.json) |
| [STD-010 Channel protection](security/channel-protection.standard.json) | Relationship: transport policy and peer verification | `application-to-origin` | [SEC-015](../controls/security/communications/sec-015.requirement.json) |
| [STD-011 Data lifecycle](compliance/data-lifecycle.standard.json) | Node: locations, retention and disposal policy | `index` | [SEC-013](../controls/security/data-protection/sec-013.requirement.json) |
| [STD-012 Model endpoint](security/model-endpoint.standard.json) | Node: provider, model, version and approval | `model` | [SEC-017](../controls/security/communications/sec-017.requirement.json) |

## Apply a standard

Validate the **complete element**, not just its extension. For example, add `"ownership": {"team": "example-platform", "capability": "catalog-read"}` to an application node. To make ownership mandatory in a consuming pattern, compose the standard into the selected node's schema. This fragment assumes a pattern file at the repository root:

```json
{
  "allOf": [
    {"$ref": "./standards/architecture/ownership.standard.json"},
    {"$ref": "./standards/security/workload-identity.standard.json"}
  ]
}
```

Retain the pattern's role constraints. Resolve references against the containing schema's `$id`; if publishing remotely, publish the standards at the corresponding versioned locations. The outer element stays open for CALM properties and other standards. Each extension object rejects unknown fields. A base CALM pass alone cannot detect a missing optional profile.

## Verify the examples

From the repository root, after `npm ci --ignore-scripts` and `pip install -r scripts/requirements.txt`:

```sh
./node_modules/.bin/calm validate -p patterns/data/cache-aside.pattern.json -a decorators/examples/cache-aside.architecture.json --strict
./node_modules/.bin/calm validate -p patterns/ai/retrieval-augmented-generation.pattern.json -a decorators/examples/retrieval-augmented-generation.architecture.json --strict
npm run verify:examples
```

To use a different installation, run [the checker](../scripts/check_examples.py) directly and pass the directory containing the official CALM 1.4 `core.json`, `flow.json`, `decorators.json` and their dependencies. It checks schema composition, sample payloads, required-field rejection, attached control configurations, flow transitions, decorator target IDs and control references. It is a fixture check, not a project compliance engine. It does not verify external evidence, approvals or runtime targets.

When extending the catalog, assign a unique filename and ID, add one documented example, run `npm run build`, and rerun both checks. Keep design objectives on components and measured results in separate records.
