# SaaS workspace architecture — implementation blueprint

## Status

Architecture blueprint plus an unexecuted PostgreSQL schema draft. `db/migrations/0001_workspace_foundation.sql` defines the initial tables, constraints, indexes and row-level security policies. It has been committed for review only; it has not been applied to any database, and no infrastructure or identity provider has been provisioned.

The current Streamlit application is still a single-workspace prototype. The authorization policy in `src/access_control.py` is a tested domain primitive, not an end-to-end security boundary.

## Target request flow

1. An OIDC-compatible identity provider authenticates the user.
2. The backend validates the identity token (issuer, audience, signature, expiry and nonce) and derives the immutable subject identifier.
3. The server loads an active membership for the requested workspace.
4. The authorization policy checks the membership role and requested permission.
5. The data-access layer derives the workspace scope from the verified membership. It must never trust a client-supplied `workspace_id` as proof of access.
6. Every read, write, export and background job is scoped to that workspace.
7. Audit events record actor, workspace, action, resource and timestamp without storing secrets or raw customer payloads.

## Initial role matrix

| Capability | Owner | Admin | Analyst | Viewer |
|---|---:|---:|---:|---:|
| View dashboard | Yes | Yes | Yes | Yes |
| Import data | Yes | Yes | Yes | No |
| Export data | Yes | Yes | Yes | No |
| Manage members | Yes | Yes | No | No |
| Manage workspace | Yes | Yes | No | No |

The matrix is implemented in `src/access_control.py`. Any future change to this matrix must update its tests and this document together.

## Persistence model

The initial schema draft is at `db/migrations/0001_workspace_foundation.sql`. It includes these PostgreSQL entities:

- `workspaces`: workspace identity, display name, status and timestamps.
- `workspace_memberships`: workspace ID, external identity subject, role, active state and timestamps. Unique constraint on (workspace_id, identity_subject).
- `data_sources`: workspace-owned source metadata, connector type, configuration reference and status. Secrets belong in a secret manager, never in this table as plaintext.
- `import_jobs`: workspace ID, source, requested by, status, row counts, safe error code and timestamps. Use an idempotency key scoped to workspace.
- `audit_events`: workspace ID, actor subject, action, resource type/ID, outcome and timestamp.

Use composite foreign keys or equivalent constraints to prevent a child record from referencing a parent in another workspace. Index workspace IDs on all tenant-owned tables. The schema enables and forces row-level security on tenant-owned tables. Policies compare `workspace_id` with the transaction-local `app.current_workspace_id` setting. This is defense in depth, not identity verification: only a trusted backend may set this value after authentication and membership checks. Use a dedicated runtime database role that does not own the tables and has neither superuser nor `BYPASSRLS`; never expose arbitrary SQL or direct database credentials to clients. Application authorization and scoped queries remain mandatory.

## Implemented database primitives

- `api/database.py` creates SQLAlchemy engines and session factories lazily; importing the API does not connect to a database.
- Standard PostgreSQL URLs use the installed psycopg 3 driver.
- `WorkspaceContext` is an immutable contract carrying a UUID workspace identifier and a verified identity subject. It must only be constructed after identity verification and active membership checks.
- `workspace_transaction` starts a transaction and applies `set_config('app.current_workspace_id', ..., true)` before yielding the session. The setting is transaction-local and is cleared by PostgreSQL when the transaction ends.
- The helper rejects non-PostgreSQL sessions rather than implying SQLite offers equivalent RLS protections.
- Unit tests cover missing configuration, lazy engine creation, context validation and the non-PostgreSQL fail-closed behavior.

These are infrastructure primitives, not authentication. No route currently accepts a workspace ID or exposes database reads/writes. Do not construct a context from untrusted client input.

## Data isolation rules

- Derive tenant scope on the server after authentication and membership validation.
- Require workspace scope in every repository method; avoid unscoped "get by ID" helpers for tenant-owned records.
- Include workspace ID in uniqueness constraints where identifiers are tenant-local.
- Use private object storage paths partitioned by opaque workspace IDs for future uploads; use short-lived signed URLs and enforce authorization before issuing them.
- Keep raw upload content out of logs. Store import status and quality summaries separately from source payloads.
- Background tasks must carry a verified workspace context and re-check that the membership or service authorization remains valid.
- Exports must use the same tenant-scoped query path as dashboard reads.

## Rollout sequence

1. Complete domain contracts and authorization tests. (Started)
2. Select and configure an identity provider; validate OIDC tokens server-side.
3. Review `db/migrations/0001_workspace_foundation.sql`, then apply it only to an isolated development database and validate RLS using the same restricted runtime role intended for the application. Production migrations remain a separate, explicitly approved release.
4. Add tenant-scoped repositories and integration tests that attempt cross-workspace reads, writes and exports.
5. Replace the single-workspace Streamlit prototype with an authenticated server boundary or a web application architecture that supports it.
6. Add operational controls: backups, retention, encryption, secret management, audit review, rate limits and incident procedures.

## Release gates

Do not connect live customer data or claim production tenant isolation until all of the following are true:

- Identity is cryptographically verified server-side.
- Membership and role checks run on every protected operation.
- All tenant-owned persistence and object storage enforce workspace scope.
- Automated integration tests prove cross-tenant access is denied.
- Database migrations have been reviewed and tested on an isolated non-production database.
- Operational controls and data-retention requirements are documented.

The SQL file is a draft migration only. No database migration has been executed, no production database has been touched, and no external service provisioning or deployment is authorized.
