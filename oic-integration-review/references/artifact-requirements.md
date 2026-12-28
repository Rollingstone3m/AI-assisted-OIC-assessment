# Input requirements
| Artifact | Design | Implementation | Pre-live | Incident | Comprehensive |
|---|---|---|---|---|---|
| FDD / TDD | Required (draft acceptable) | Required | Required | Required for full design evaluation | Required |
| Strategy | Optional | Optional | Optional | Optional | Optional |
| IAR/PAR/CAR or extracted source | N/A | Required | Required | Required for code RCA | Required |
| DB code and child dependencies | If relevant design | Required if used | Required if used | Required if relevant | Required if used |
| SIT/UAT cases and results | Planned cases | Recommended | Required for readiness claim | Relevant regression tests | Required for readiness claim |
| Incident description, timestamps, environment/version | N/A | N/A | If relevant | Required | If issues exist |
| Failed/successful instance logs | N/A | Optional | Recommended | Required for runtime RCA | If issues exist |

Place design documents in `01-design`, original archives, SQL, XSLT, WSDL/XSD and dependent code in `02-source-code`, sanitized logs and deployment evidence in `03-runtime-evidence`, test cases/results in `04-testing`. Put shared strategy in `_shared/01-design`. Request integration inventory, source/target contracts, sample masked payloads, schedule and timezone, volume/peak/concurrency, SLA/RTO/RPO, operational runbook, reconciliation controls, environment configuration without secrets, deployment/version history and known defects where relevant. DB pack: packages/specs/bodies, procedures/functions, tables, views, indexes, constraints, triggers, sequences, types, synonyms, grants, jobs, dependencies; relevant execution plans and anonymized diagnostics when available. Request external contracts and target business error semantics. Capture document revision/approval state. If design artifacts conflict, report conflict and ask owner to resolve; no invented precedence except applicable security/platform constraints. For incident ask actual versus expected, frequency, impact, first/last occurrence and business transaction IDs masked; include nearby successful comparisons. For connected mode OIC cannot supply business design docs or external DB objects; source archive may omit overrides/shared connections.
