# Deliverables
Create `06-reports/<UTC-run-id>/` with relevant files below; no empty placeholder reports. Include integration ID, project, environment, version, mode, source hashes, date, scope, exclusions, evidence limitations and status in summary. Use relative links and stable finding IDs (OIC-FIND-001 etc., scoped to integration). Keep history, update manifest and current findings register with references to previous runs.

| File | Contents |
|---|---|
| 00-assessment-summary.md | Executive summary, top business risks, score/coverage, readiness gate, blockers, recommended actions |
| 01-artifact-inventory.md | Artifact/path, type, revision, environment, origin, hash, retrieved date, approval, missing/requested reason |
| 02-integration-architecture.md | Source/target, flow, dependencies, contracts, transaction boundaries, diagram (Mermaid optional), unknowns |
| 03-design-assessment.md | Strategy/FDD/TDD alignment, architecture controls and gaps |
| 04-code-review.md | Orchestration, mappings, DB, dependencies, security, performance controls with evidence |
| 05-requirements-traceability.md | Req ID, FDD section, TDD section, code/action, test ID/result, status, finding ID; separate inferred requirements |
| 06-production-issue-rca.md | Timeline, symptoms, impact, hypotheses/evidence/counterevidence, confidence, containment and permanent actions |
| 07-test-gap-analysis.md | Test ID, requirement/finding, prerequisites, input, steps, expected OIC/target/DB results, negative/recovery assertions, actual status |
| 08-remediation-plan.md | Prioritized actions, owner role, dependencies, effort estimate labeled assumption, acceptance and rollback |
| 09-production-readiness.md | Control counts, score/coverage, gates, residual risks, human approval status |
| 10-findings-register.md | All findings, stable IDs, severity/confidence, status, first/last seen, evidence links and verification |

Finding template: ID/title; category; severity and rationale; confidence; condition and expected behavior; exact artifact/path/line or action/log instance/time; actual evidence (redacted); causal mechanism vs hypothesis; business impact; remediation; regression tests and expected results; owner role; status (open, mitigated, fixed-static, verified-tested, accepted by named human, not assessable); version and dates. Preserve status history. Do not claim a fix is tested without test execution evidence.

For project review create `integration-reviews/_project-reports/<run>/summary.md` with inventory, scope and missing integrations, per-integration gate/score/coverage, critical findings and shared dependencies, risk clusters and remediation sequencing. Do not claim complete inventory if API pagination capped or project filters unverified.

## Business solution reports
Create `integration-reviews/SOLUTION/_solution-reports/<UTC-run-id>/` with applicable reports only. Include confirmed scope, environment, version per integration, canonical manifest and report links, source hashes, shared artifacts, gaps, exclusions and human approval status. Link to existing individual findings using integration-qualified IDs; assign stable `SOL-FIND-###` identifiers scoped to the solution for new cross-integration findings. Do not double count shared findings. Preserve history and separate unverified from confirmed risks.

| File | Contents |
|---|---|
| 00-solution-summary.md | Executive summary, scope, blockers, top business risks, gate and evidence coverage |
| 01-solution-architecture.md | End-to-end systems, flow, contracts, boundaries, dependency diagram and unknowns |
| 02-integration-inventory.md | Local and referenced members, environment, versions, source hashes, inclusion status |
| 03-requirements-traceability.md | FDD requirement, applicable integration(s), code/action, tests, status and findings; unallocated requirements |
| 04-dependency-analysis.md | Shared DB/lookup/library dependencies, execution order, cycles and missing evidence |
| 05-cross-integration-risks.md | Partial success, sequencing, replay, data integrity, reconciliation and failure propagation |
| 06-test-gap-analysis.md | End-to-end, negative, recovery, concurrency and regression tests with expected results |
| 07-consolidated-findings.md | Integration-qualified findings and distinct solution findings, severity, confidence, evidence and status |
| 08-remediation-plan.md | Priorities, owners, sequencing, dependencies, acceptance and rollback |
| 09-production-readiness.md | Per-integration gates and coverage, end-to-end essential controls, residual risks and human approval |

Use the existing scoring reference for individual reviews. Do not average scores into a readiness claim; report per-integration scores and assess solution-level controls explicitly. If scope or essential evidence is missing, label the solution assessment partial/indeterminate as appropriate, and retain critical/high blockers.
