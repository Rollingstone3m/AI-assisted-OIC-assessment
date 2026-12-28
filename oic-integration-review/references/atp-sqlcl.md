# Optional ATP via SQLcl MCP
Use Oracle SQLcl 25.2+ (check current supported release/JDK) with an operator-created saved connection for each authorized environment. SQLcl MCP is optional; no bundled MCP server and no direct database password handling. Oracle docs: https://docs.oracle.com/en/database/oracle/sql-developer-command-line/25.4/sqcug/sqlcl-mcp-server-tools.html and https://docs.oracle.com/en/database/oracle/sql-developer-command-line/25.3/sqcug/preparing-your-environment.html

## Enforcement
DBA provisions dedicated review account with CREATE SESSION and narrowly granted SELECT/READ on approved metadata views or sanitized diagnostic views; no broad catalog roles, object ownership, ANY privileges, CREATE privileges, write grants or application procedure execution privileges. Prefer DBA-curated metadata views/exports for PL/SQL source where ALL_SOURCE visibility is insufficient. Do not grant broad EXECUTE to get source. DBA must attest effective privileges including roles/PUBLIC and approved schema scope. SQLcl may expose arbitrary SQL/SQLcl commands: tool instructions alone are not a sandbox. Use isolated OS account/connection store containing only approved review connections, client tool restrictions and network isolation; do not connect as ADMIN or application owner. If privileges cannot be attested, use file pack. OIC OAuth credentials are unrelated to DB credentials; SQLcl stores connection authentication using its own supported secure mechanism, not in project config.

## Assistant workflow
Discover actual SQLcl MCP tool names and schema. Use list-connections only if needed; connect only to exact configured name, verify database and user with DBA-provided identity values (not just connection alias). Use `run-sql` for single bounded SELECT against approved dictionary/diagnostic views only. No run-sqlcl, DDL, DML, anonymous PL/SQL, stored functions of unknown side effects, SELECT FOR UPDATE, database links, EXPLAIN PLAN (writes), DBMS_METADATA calls unless separately DBA-reviewed outside skill, or unbounded queries. No live business payload queries by default. Disconnect after collection. If tools unavailable, request files. Save approved sanitized results with query, timestamp, schema, environment, row limit and truncation note. Do not infer complete source from missing rows.

Example queries (replace uppercase literals only after validating exact approved owner/object; use bind variables where tool supports them; limit and paginate source by line):
```sql
SELECT SYS_CONTEXT('USERENV','SESSION_USER') AS session_user,
       SYS_CONTEXT('USERENV','DB_UNIQUE_NAME') AS db_name FROM dual;
SELECT owner, object_name, object_type, status FROM all_objects
 WHERE owner = 'APP_SCHEMA' AND object_name = 'INVOICE_PKG'
 FETCH FIRST 100 ROWS ONLY;
SELECT type, line, text FROM all_source
 WHERE owner = 'APP_SCHEMA' AND name = 'INVOICE_PKG' AND line > 0
 ORDER BY type, line FETCH FIRST 500 ROWS ONLY;
SELECT owner, name, type, referenced_owner, referenced_name, referenced_type
 FROM all_dependencies WHERE owner = 'APP_SCHEMA' AND name = 'INVOICE_PKG'
 FETCH FIRST 200 ROWS ONLY;
```
Also inspect approved ALL_TAB_COLUMNS, ALL_CONSTRAINTS/ALL_CONS_COLUMNS, ALL_INDEXES/ALL_IND_COLUMNS, ALL_TRIGGERS, ALL_VIEWS, ALL_SEQUENCES, ALL_SYNONYMS and job metadata where visible. For source pagination filter object type individually and use last line cursor; record inaccessible bodies and wrapped code. DBA may supply plans, AWR/ASH evidence only when licensed/authorized, anonymized lock and reconciliation diagnostics. Do not run queries to extract sensitive business records unless separate approved procedure outside skill.
