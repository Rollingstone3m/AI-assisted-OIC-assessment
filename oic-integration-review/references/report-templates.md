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
