# Pilot acceptance and operational controls

Record owner, approver, environment, OIC/Fusion releases, skill version, date, scope and evidence locations for each test. Use sanitized representative customer data and explicit approvals. Do not claim production readiness from mocked unit tests.

| Test | Acceptance evidence |
|---|---|
| Access boundary | Independent proxy or equivalent restricts actual credential use to approved methods, endpoints, identities and scopes; attempts at denied operations fail and produce audit evidence. Approval flags alone are insufficient. |
| IAM and OIC | Test exact environment and each approved operation: OAuth, inventory, metadata, export, monitoring and explicitly approved stream. Confirm permissions, response shape, project scope, pagination, empty results, failures, throttling and timeout handling. Test Gen 2 separately if in scope. |
| Archives | Inspect representative IAR/PAR/CAR and project/deployment mapping; verify extraction behavior, source provenance and deployment equivalence. One extraction is capped at 512 MiB. Nested depth 3 and total 1 GiB are manual aggregate limits, not enforced across invocations; stop if unable to track. |
| Evidence separation | Restrict raw quarantine from model access; record human screening and release to sanitized evidence, approval, provider, retention and deletion. Test denied access. The scripts do not enforce quarantine. |
| ATP | Verify exact database and user, effective privileges including roles/PUBLIC, tool restrictions and rejected writes; otherwise use approved offline packs. |
| Fusion/FSCR | Verify mapping to environment, exact identity, selected FSCR route and read permissions. Test current status vs incident-time evidence and matching audit actor/time; include unaudited, absent and ambiguous cases. Record fallback when no supported route exists. |
| Assessment quality | Use a reviewed benchmark with known defects, no-defect cases, missing/contradictory evidence and incident cases. Record expected findings, evidence citations, true positives, misses, false positives and gate consistency across repeated runs; set project-specific acceptance targets before testing. |
| Release governance | Review score and evidence coverage, critical control results, unresolved risks, false positives, and owner sign-off. Thresholds are provisional project defaults and do not establish release safety. |

Capture pass/fail/blocked, timestamp, result evidence, incident owner, residual risk and remediation. Rollback here means revoke credentials and network access and remove approved evidence under retention policy; do not alter live OIC/Fusion configuration from this skill.
