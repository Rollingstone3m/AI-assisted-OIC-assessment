# Review checklist
For each applicable control record pass/partial/fail/unknown/N/A, evidence, business consequence and recommended validation. Do not infer absence from a missing export. Inspect actual artifacts, not filenames alone.

| Domain | Controls |
|---|---|
| Requirements | Explicit use cases, actors, acceptance criteria, business rules, negative paths, ownership, SLA, data reconciliation, missed scenarios; trace FDD/TDD/actions/tests |
| Architecture | Appropriate sync/async/scheduled/file/event patterns, coupling, contracts, transaction boundaries, failure isolation, child flows, dependency cycles, version compatibility, environment portability |
| OIC orchestration | Trigger/invoke contracts, scopes, loops, switches, assignments, stage files, variables, global/scope fault handlers, error propagation, response semantics, parallel execution, nested calls |
| Mapping | XSLT expressions, namespaces, cardinality, optional fields, null/empty/default distinctions, date/timezone/DST, numeric precision, encoding, escaping, lookup fallback, unmapped fields, schema evolution |
| Recovery | Idempotency key and persistence, atomic duplicate checks, retry classification/backoff/bounds, ambiguous commit outcome, manual replay, partial batch checkpoint, poison records, dead letters, compensations |
| Data integrity | Source/target counts and control totals, uniqueness, referential integrity, ordering, late arrivals, deletes/corrections, watermark advancement, concurrent writes, no silent drops, transaction ownership |
| Performance | Peak vs average, pagination termination, chunking, N+1 calls, large files/payloads, memory, throttling, backpressure, timeout budget, concurrency, rate limits verified by version, load test evidence |
| Schedule | Timezone, overlapping runs, missed windows, upstream availability, watermark consistency, catch-up, rerun semantics, calendar cutoffs |
| DB/ATP | SQL joins/filter selectivity, bind variables, indexes and actual plans, bulk operations, row locking/deadlocks, commit placement, autonomous transactions, exception propagation, constraints, grants, dynamic SQL, scheduler |
| Security | Least privilege, OAuth/TLS, endpoints/allowlists, secret handling, PII minimization, log retention, injection, file/path validation, segregation of environments |
| Fusion | REST/SOAP contract and business errors even on HTTP success, FBDI upload/import/ESS polling and final statuses, callback correlation, pagination, incremental extracts, duplicate prevention, reconciliation |
| Operations | Tracking identifiers, instance correlation, meaningful alerts, error taxonomy, runbook, support handoff, retention, auditability, SLA monitoring, recovery ownership |
| Maintainability | Naming, modularity, reusable lookup/library versions, dead logic, configuration externalization, meaningful documentation, dependency inventory |
| Release | Version mapping, activation state, environment overrides, deployment order, rollback compatibility, cutover/reconciliation, shared connection/lookup differences |
| Testing | Positive, negative, boundary, duplicate, concurrent, recovery, scale, security, contract change, regression, end-to-end reconciliation, actual executed results |

## Proactive failure scenarios
Challenge timeout after target commit, repeated payload and simultaneous duplicates, partial batch success, unavailable upstream/target, HTTP 429/5xx vs permanent 4xx, HTTP success with business failure, malformed/null/oversized payload, pagination boundary and repeated page, late/out-of-order events, expired credentials, overlapping schedules, missed callback, ESS failure after upload, DB lock/rollback and network loss, lost tracking ID, schema changes and manual resubmission. For each relevant scenario identify expected controls, actual evidence, missing test and impact. Add domain-specific scenarios e.g. closed periods, currency precision, terminated worker, retroactive effective date. Do not assert platform-specific behavior without evidence.
