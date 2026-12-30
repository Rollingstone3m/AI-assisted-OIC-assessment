# OIC Integration Review | Installation and usage
Version 1.1.0 — portable Agent Skill for Oracle Integration 3 and legacy Gen 2. No model-specific APIs or mandatory MCP server. Requires a filesystem-enabled assistant, Python 3.10+, customer-approved AI processing and optional outbound HTTPS. No Python packages needed. SQLcl MCP is optional. The assistant generates assessments; the utilities collect evidence, not automatic defect verdicts.

## 1. Install
Extract the ZIP and copy the entire `oic-integration-review` directory (not just SKILL.md) into your project:

| Assistant | Directory relative to project | Invocation |
|---|---|---|
| Codex | `.agents/skills/oic-integration-review/` | `$oic-integration-review` or name in prompt |
| Claude Code | `.claude/skills/oic-integration-review/` | `/oic-integration-review` |
| Gemini CLI | `.gemini/skills/oic-integration-review/` or `.agents/skills/` | Name skill in prompt; approve activation |
| Other assistants | Any accessible directory | Explicitly ask it to read SKILL.md and linked references |

Start the assistant from project root. Confirm skill discovery (restart if needed). Keep copies synchronized; use one canonical version in source control, not customer evidence. Official guides: https://developers.openai.com/codex/skills/ ; https://code.claude.com/docs/en/skills ; https://geminicli.com/docs/cli/skills/ .

## 2. Offline mode
Ask: `Use oic-integration-review to comprehensively audit INT-001, OIC code AP_INVOICE_IMPORT, version 01.00.0000, UAT. Create the workspace and tell me which evidence is missing.`
The assistant creates `integration-reviews/INT-001/` with design, source, runtime, testing, analysis, reports and proposed-fixes subfolders. Place FDD/TDD in 01-design, archive and SQL code in 02-source-code, sanitized logs in 03-runtime-evidence, tests in 04-testing. Optional strategy goes in `integration-reviews/_shared/01-design`. It inventories before requesting missing items. Manual mode does not require credentials. Never overwrite existing artifacts; use versioned/run subdirectories.

## 3. OCI IAM confidential application (connected or hybrid)
1. In OCI Console navigate Identity & Security > Domains > appropriate identity domain > Applications > Add application > Confidential application (labels vary). Use the identity domain associated with the OIC instance. Name e.g. OIC-AI-REVIEW. Enable client configuration and Client Credentials grant. Configure authorized resource/scope for the OIC Developer APIs according to Oracle's instance-specific instructions. Use least broad API scope; do not invent scope from hostname.
2. Assign the application the minimum required OIC application roles for the selected instance(s). Oracle documents ServiceUser as minimum Developer API role; ServiceMonitor is monitoring-oriented and alone may not authorize these APIs. Test each needed read/export operation; add ServiceDeveloper only if necessary and explicitly approved. Never assign administrator for review. Project RBAC may further constrain access. Activate application. A single app per environment is supported, not separate design/monitor apps; if the same identity-domain application is intentionally shared across environments, reference its same env variable names but verify explicit grants and each target scope. Prefer environment isolation, especially PROD.
3. Obtain client ID and secret from the application, and identity-domain token endpoint (`https://<domain>/oauth2/v1/token`). Obtain exact scope from OIC resource application per Oracle docs and design-time hostname and service instance name from OIC About. Legacy Gen 2 may differ in identity provider and API support; use correct documented endpoints and manual fallback. No secrets in JSON configuration, chat, arguments or Git. An approved private project .env is the sole optional plaintext credential file.
4. Copy `assets/oic-config.example.json` to project root as `oic-config.json`. Replace placeholders; add SIT/UAT/custom environments using the same schema. JSON deliberately avoids YAML dependency. One credential pair reference per environment, no embedded tokens. For pilot use, create a private `.env` next to `oic-config.json` in the project root (not in the skill directory). Example:
```dotenv
OIC_DEV_CLIENT_ID=your_dev_client_id
OIC_DEV_CLIENT_SECRET=your_dev_client_secret
OIC_PROD_CLIENT_ID=your_prod_client_id
OIC_PROD_CLIENT_SECRET=your_prod_client_secret
```
Match these names exactly to `client_id_env` and `client_secret_env` in each JSON environment. Keep the exact OAuth scope in JSON. The client reads the adjacent `.env` automatically, without exporting variables or changing the OS environment. If the file exists, both selected credentials must be present and nonempty; there is no OS fallback. If absent, the original process environment mechanism applies. Use UTF-8, one NAME=value per line, blank lines or full-line # comments; optional matching outer quotes are removed. Values are literal: no shell execution, expansion, escape decoding or inline comments. Duplicate names and malformed lines are rejected. Do not use symlinked configuration paths or .env files. Restrict permissions (e.g. `chmod 600 .env` on Unix; private ACL on Windows), exclude from Git and do not allow the assistant to read it directly. Use only with customer approval.

Alternatively, omit `.env` and set env vars securely before launching assistant; example Bash (disable shell tracing):
```bash
read -r -p 'Client ID: ' OIC_DEV_CLIENT_ID
read -r -s -p 'Client secret: ' OIC_DEV_CLIENT_SECRET; echo
export OIC_DEV_CLIENT_ID OIC_DEV_CLIENT_SECRET
```
PowerShell users should inject via approved secret mechanism or interactive secure prompt into the process environment; do not type secrets in command history. Remove variables after use. Environment variables can be accessible to other processes/agents; use isolated session and approved execution permissions. Never run `env`, `printenv` or debug traces to troubleshoot credentials.
5. Confirm network allowlists/private connectivity, TLS trust and customer approval. Use `validate` against exact environment; success only proves token and list permission, not archive/monitor permission. Run specific operations as needed. On 401/403 ask IAM admin; do not escalate automatically. On unsupported API or non-JSON response use manual exports. Generation 2 is best-effort compatibility; verify version-specific API documentation.

Oracle references: https://docs.oracle.com/en/cloud/paas/application-integration/integrations-user/invoke-oracle-integration-developer-apis-from-external-client.html ; https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/rest-endpoints.html ; https://docs.oracle.com/en/cloud/paas/integration-cloud/rest-api/index.html .

## 4. Utilities and examples
From project root set `SKILL_DIR` to the installed skill directory. Create evidence directories first; examples use new files in existing paths. Use `--help` for full options. Python writes response bytes to local file, never to stdout; provenance sidecar includes hash and scope. All output is unreviewed customer data: screen offline before AI reads it.
```bash
python "$SKILL_DIR/scripts/workspace.py" . INT-001
python "$SKILL_DIR/scripts/oic_client.py" --config oic-config.json --env DEV validate --out integration-reviews/INT-001/05-analysis/connection-check.json
python "$SKILL_DIR/scripts/oic_client.py" --config oic-config.json --env DEV list --limit 50 --offset 0 --out integration-reviews/INT-001/05-analysis/inventory-page-0.json
python "$SKILL_DIR/scripts/oic_client.py" --config oic-config.json --env DEV export-iar --id 'AP_INVOICE_IMPORT|01.00.0000' --out integration-reviews/INT-001/02-source-code/invoice.iar
python "$SKILL_DIR/scripts/extract_archives.py" integration-reviews/INT-001/02-source-code/invoice.iar integration-reviews/INT-001/05-analysis/invoice-extracted
python "$SKILL_DIR/scripts/oic_client.py" --config oic-config.json --env PROD instances --code AP_INVOICE_IMPORT --version 01.00.0000 --status FAILED --window 1d --limit 50 --out integration-reviews/INT-001/03-runtime-evidence/failed.json
```
For successes use `--status COMPLETED --limit 10` and different filename. For project use `projects` then `project-integrations --project PROJECT_CODE`; paginate with `--offset` until documented has-more/total or no more entries; stop if scope unknown or capped. `metadata --id CODE|VERSION`, `connections`, `lookups`, `libraries` retrieve metadata where permitted; retrieve additional dependency artifacts manually if unsupported. `export-par --id PACKAGE` retrieves package. `export-car --id PROJECT --approved` performs documented POST project export only, not mutation; requires explicit human approval of whole project contents; request manual CAR if unsupported (including required request schema or deployment-specific export). OIC3 individual project integrations cannot always be exported as IAR; use approved project/deployment CAR. Review only in-scope contents. Archive exports may not reflect deployed version or environment overrides. Nested archive extraction is manual per archive, cap total review expansion to 1 GiB and depth 3.

Activity Stream retrieval: metadata can contain tracking data; screen all responses. Streams may embed payloads even if no large-payload endpoint is called. Set `allow_sensitive_streams` true only after approved scope, then run `stream --id INSTANCE_ID --approved --out <new-path>` after confirming the instance belongs to target environment/code/version. Explicit approval is not authorization to send raw payload to AI; separately approve and sanitize before model access. The utility never invokes the large-payload API. For seven-day or custom incident windows, the utility supports only documented rolling 1h/6h/1d/2d/3d windows; for earlier slices obtain manual exports or an independently reviewed version-specific extension (do not bypass allowlist). No automatic retention assumptions. Record sample bias and caps.

Endpoint docs: https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-integrations-id-archive-get.html ; https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-projects-id-archive-post.html ; https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-monitoring-instances-get.html ; https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/op-ic-api-integration-v1-monitoring-instances-id-activitystreamdetails-get.html .

## 5. Optional ATP SQLcl MCP
Install supported SQLcl (25.2+) and supported JDK (17/21 per 25.3 guide). DBA creates restricted account and approves views/schema. In SQLcl create a named saved connection using its supported connection manager or SQL Developer for VS Code, with secure saved authentication. Verify the actual DB and username; never use application owner or ADMIN. Use a separate OS account/store with only authorized review connections. See `references/atp-sqlcl.md` for privileges and query patterns. Configure `atp_connection` per environment.

Launch server using absolute SQLcl executable and `-mcp` argument. Example MCP client JSON (merge with existing settings; do not overwrite):
```json
{"mcpServers":{"sqlcl":{"command":"/absolute/path/to/sqlcl/bin/sql","args":["-mcp"]}}}
```
Claude Code: `claude mcp add --transport stdio sqlcl -- /absolute/path/to/sql -mcp` (choose project scope if appropriate). Gemini CLI: merge JSON into `.gemini/settings.json`. Codex: add to approved project/user config TOML:
```toml
[mcp_servers.sqlcl]
command = "/absolute/path/to/sql"
args = ["-mcp"]
```
Verify actual client version and MCP discovery, tool permissions and named connection. Do not enable unrestricted SQL tools or auto-approve; if client cannot limit tools or DBA cannot attest effective read-only privileges, use file-based code pack. SQLcl server can execute write operations, so a prompt or connection alias is not a security boundary. No MCP installation is needed for OIC itself.

## 6. Example requests
- `Design review INT-001 using FDD/TDD only; identify missing functional and resilience requirements.`
- `Hybrid comprehensive review INT-001 in UAT, exact version 01.00.0000. Retrieve OIC source, use approved ATP SQLcl connection for referenced package metadata, and ask for missing local documents.`
- `Investigate duplicate invoices in PROD for INT-001, affected time range and masked transaction ID provided. Compare failed and successful instances; request permission before activity stream collection.`
- `Assess all integrations in Finance project in UAT, list scope first, then create per-integration reports and consolidated readiness summary.`
- `Reassess INT-001 against previous findings, version 01.01.0000; prepare proposed patches separately only if requested.`

## 7. Operational security and limitations
Use approved encrypted storage, restrictive filesystem permissions/ACL, separate project and environment workspaces and retention schedule. Exclude `integration-reviews/`, `oic-config.json`, `.env*`, wallets, logs and customer code from Git unless approved secure repository policy explicitly permits. Human-approved offline redaction is necessary; no generic sanitizer can reliably remove all PII or secrets from XML, source and error messages. No external document connectors, no autonomous production changes, no live test execution. The client is not a sandbox; use IAM and isolated credentials or a controlled proxy for strong enforcement. Do not let assistants run arbitrary network/shell calls with privileged credentials. Review output recommendations with architects and business owners. Local mock tests cover routing and extraction, not real IAM/OIC/ATP interoperability. Gen 2, project export request body, role permissions, and client setup must be verified in customer nonproduction before production. See `TESTING.md` for local checks.

## 8. Business solution grouping (v1.1.0)
Use a logical business solution identifier, independent of an OIC project code. From project root:
```bash
SKILL_DIR=.agents/skills/oic-integration-review
python3 "$SKILL_DIR/scripts/workspace.py" . IXM_IMPORT_LOCATIONS --solution HADIR
python3 "$SKILL_DIR/scripts/workspace.py" . IXM_IMPORT_EMPLOYEES --solution HADIR
```
Without `--solution`, the existing standalone command and layout remain unchanged. The initializer creates:
```
integration-reviews/
  _shared/01-design/               # project strategy
  HADIR/
    _shared/01-design/             # common FDD/TDD
    _shared/02-source-code/        # common DB code and contracts
    _shared/04-testing/            # common tests
    solution-manifest.md
    IXM_IMPORT_LOCATIONS/          # existing seven integration subfolders
    IXM_IMPORT_EMPLOYEES/
    _solution-reports/             # one subdirectory per assessment run
```
Put common documents in the shared solution folders once. Integration-specific documents stay in each integration folder. The assistant checks all applicable levels, flags conflicts and requests only missing evidence. Use the returned integration directory for subsequent API output and extraction paths; keep `--config oic-config.json` at the project root. For example (replace version with verified version, use a new run directory):
```bash
mkdir -p integration-reviews/HADIR/IXM_IMPORT_LOCATIONS/02-source-code/run-001
python3 "$SKILL_DIR/scripts/oic_client.py" --config oic-config.json --env TEST export-iar --id 'IXM_IMPORT_LOCATIONS|01.00.0000' --out integration-reviews/HADIR/IXM_IMPORT_LOCATIONS/02-source-code/run-001/locations.iar
```
Example prompt: `Use oic-integration-review to perform a hybrid implementation review of solution HADIR in TEST. Confirm integration scope, use the common FDD/TDD, retrieve source, review each integration and generate consolidated solution reports. Do not modify live resources.`
For individual review specify both solution and integration. Existing standalone or other solution reviews must not be duplicated or moved automatically; reference their canonical manifests and confirm scope. Use a unique inventory identifier for distinct integrations with the same code. The initializer rejects collisions and symlinks, does not migrate evidence, and appends local members without replacing manifest content. It creates directories and manifests only; the assistant performs document discovery, dependency analysis and reporting. Use one writer at a time per workspace.

## 9. Incremental upgrade from 1.0.1
Close the assistant and back up the existing skill outside the workspace. Extract the new ZIP to a temporary directory. Replace exactly these six files in the existing skill directory:
- `SKILL.md`
- `README.md`
- `TESTING.md`
- `scripts/workspace.py`
- `scripts/test_local.py`
- `references/report-templates.md`

Keep `.env`, `oic-config.json`, existing evidence and all other files unchanged. The macOS archive test correction (`p=pathlib.Path(t).resolve(); a=p/'a.iar'`) is included. From project root run `python3 .agents/skills/oic-integration-review/scripts/test_local.py` (adjust path for other assistants), then restart the assistant. For an upgrade directly from v1.0, replace the entire skill directory only, preserving project data; it also includes v1.0.1 credential changes. Live API and ATP permissions remain environment-specific; no authentication or TLS behavior changes in v1.1.0.
