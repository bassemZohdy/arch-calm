# TODO

Open items from the repository review of 2026-12-30. Work in progress is in pull requests, not listed here.

## Decisions needed

- [ ] **License.** The repository is public but has no license, so others have no permission to reuse the catalog. Choose one, or make the repository private.
- [ ] **Fixed role names in patterns.** Node names and descriptions are schema constants, so a consumer that names a node "Order service" instead of "Application" fails validation. Consider fixing only IDs, types and connections. Decide before the first release; loosening later is compatible, but consumers will have worked around it.
- [ ] **P1 is too broad.** About 58% of controls are P1, which weakens it as a review order. Consider keeping P1 for controls that block a design and moving pre-production checks to P2.

## Next

- [ ] Tag the first release once the open pull requests merge. This also exercises the tag-only artifact upload in the Verify workflow.
- [ ] Record sources for the remaining controls marked "Original", or confirm that they are original.
- [ ] Add flow examples for a write path, such as transactional outbox with an idempotent consumer. Only a cache read is shown today.
- [ ] Check external links on a schedule. The tests cover only local links.
- [ ] Pin GitHub Actions to commit SHAs.
