# Reusable CALM architecture catalog

Controls, patterns, standards and decorator schemas for [FINOS CALM 1.4](https://calm.finos.org/), packaged so that a service repository can pin one version of them.

| Question | Catalog | What it defines |
| --- | --- | --- |
| What connects to what? | [20 patterns](patterns/README.md) | Reusable topologies |
| What must a design declare? | [20 standards](standards/README.md) | 10 component contracts and 10 decorator payload contracts |
| What must we demonstrate? | [100 controls](controls/README.md) | Outcomes, priorities and evidence requirements |
| What changes independently of the design? | [10 decorator examples](decorators/README.md) | External records bound to architecture or flow IDs |

A pattern is a candidate solution, not a requirement or evidence of compliance.

## Start here

1. Start with a quality scenario and compare the simplest viable design with the [pattern selection guide](patterns/README.md#selection-guide).
2. [Generate and validate a CALM architecture](patterns/README.md#using-a-pattern) from the selected template. Record trade-offs and deviations in a decision record.
3. Select [component standards](standards/README.md) for the relevant nodes and relationships.
4. Choose controls by [review priority](controls/README.md#review-priority) and [attach them](controls/README.md#using-a-requirement) with project-specific evidence.
5. Attach changing context using [decorators](decorators/README.md).

For example, [Transactional Outbox](patterns/messaging/transactional-outbox.pattern.json) addresses the gap between committing a change and publishing an event. [ARC-014](controls/architecture/arc-014.requirement.json) checks publication after interruption; [ARC-006](controls/architecture/arc-006.requirement.json) separately checks consumer replay.

## Using the versioned package

`calm-common` is a private, local npm package. It ships the controls, patterns, standards and priorities with their guides. Decorator **schemas** are included; example instances, service models, scripts and tests are not, so guide links to those resolve only in the source checkout. No registry or publication credentials are required.

Build the tarball from a catalog checkout ([requirements](#verifying-a-change)):

```sh
npm ci --ignore-scripts
npm run verify
```

This leaves the tested tarball and its SHA-256 checksum in `dist/`. Copy the tarball into the consuming service's `vendor/` directory and run once in that service:

```sh
npm install --save-dev --save-exact --ignore-scripts ./vendor/calm-common-0.1.0.tgz @finos/calm-cli@1.78.0
```

Keep the tarball, manifest and lockfile together. In a Docker builder, copy these inputs before `npm ci --include=dev --ignore-scripts`, then copy the service's architecture and its local dependencies before running the commands below. The example expects a service implementing PAT-014; substitute the applicable pattern or omit `-p` for base validation.

```sh
./node_modules/.bin/calm validate --strict -a service.architecture.json -p node_modules/calm-common/patterns/data/cache-aside.pattern.json
./node_modules/.bin/calm docify -a service.architecture.json -o site
```

Keep service-specific architectures, evidence and generated output in the owning project. `docify` creates site sources, not a built static site. Keep the CLI and catalog out of the runtime image. For remote references outside the package, pin the referenced assets and supply a service-owned `-u` URL mapping to both commands.

## Verifying a change

Requires Node 22.18+ or 24, npm and Python 3.10+. `verify:examples` also needs `pip install -r scripts/requirements.txt`, preferably in a virtual environment.

| Command | What it checks |
| --- | --- |
| `npm test` | Fast feedback: packs the catalog, installs it offline into a temporary service, generates, validates and documents a model, and confirms that a missing node is rejected |
| `npm run verify` | Stale generated tables, schema IDs, catalog registries, document links and strict CALM generation for every pattern; then the consumer test, keeping the tarball |
| `npm run verify:examples` | Every control, pattern and standard schema accepts a conforming instance and rejects broken ones; every example target resolves |

The [Verify workflow](.github/workflows/verify.yml) runs both `verify` commands on pull requests, on `main` and on version tags.

## Maintaining the catalog

- **Controls:** edit the schemas under `controls/`, assign each ID exactly once in [priorities.json](priorities.json), then run `npm run build` to refresh the tables and counts. Record sources in `$comment` as `Label: https://...`, separated by `; `. Add new security subfolders to `DOMAINS` in [the generator](scripts/build_catalog.py).
- **Patterns:** follow the [pattern authoring rules](patterns/README.md#adding-a-pattern).
- **Standards and decorators:** follow [extending the standards](standards/README.md#verify-the-examples).

Keep IDs unique and stable; never reuse a retired one.

### Releasing

Increment the major version for incompatible paths, IDs or contracts, minor for compatible additions, and patch for compatible corrections. Never replace the contents of a released version.

Tag the commit `v` plus the package version. The workflow checks that they match, runs both `verify` commands and keeps the tested tarball and checksum as a build artifact. Store that pair unchanged; do not repack. Before use, run `shasum -a 256 -c calm-common-<version>.tgz.sha256` beside the tarball, and only accept checksums from a trusted build. Test the new tarball before updating consumer lockfiles.

## License

[MIT](LICENSE). Linked third-party guidance keeps its own terms.
