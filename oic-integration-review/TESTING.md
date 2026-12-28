# Validation
Run `python scripts/test_local.py` from the skill directory. Local tests cover workspace creation and preservation, unsafe integration identifier rejection, ZIP extraction and traversal rejection, scoped monitoring filter encoding, rejection of unsupported operations and approval gates. No live service, credentials, real customer archives, OAuth roles, SQLcl MCP client or actual OIC endpoint were tested. Validate in a nonproduction customer instance before PROD. Archive export POST body and Gen 2 API behavior are compatibility candidates, not guaranteed. Do not weaken safeguards to obtain access.


Additional pilot tests and success evidence are specified in `references/pilot-acceptance.md`. Automated local tests do not exercise live FSCR, Fusion audit history, permission enforcement, quarantine, real archives or AI finding accuracy. `test_archives` resolves the OS temporary directory before applying the extractor's non-symlink parent check.

