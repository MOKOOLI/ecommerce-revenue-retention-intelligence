# Commerce Intelligence — Revenue & Retention Platform

A decision platform for online retailers that connects revenue performance, product economics and customer retention in one workspace.

## Product direction

The project is evolving from a static analytics report into a filterable commercial command center. The first product increment adds an executive-style dark Streamlit experience with metrics recalculated from the selected date range, sales channels, regions and categories.

## Current capabilities

- Data cleaning and validation for order exports
- Net revenue, gross profit, margin, AOV and repeat-customer metrics
- Monthly revenue and profit trends
- Cohort retention and RFM customer segmentation
- Product and category profitability, including discount exposure
- Conservative 90-day revenue forecast
- Customer action list with segment-based retention suggestions
- CSV exports for filtered orders and customer actions
- In-session CSV and Excel (.xlsx) import with required-column validation, duplicate detection and a visible data-quality report
- Framework-independent workspace roles and permission checks (policy foundation)
- Interactive three-step business onboarding preview (session-only setup brief; no account creation)
- Premium workspace profile and team directory preview page (session-only sample data)
- Commerce data connections roadmap page for Shopify, WooCommerce, CSV/Excel, REST APIs and future warehouse integrations
- FastAPI service foundation with liveness/readiness probes, platform metadata and a validated non-persistent onboarding preview endpoint
- Lazy SQLAlchemy engine/session factory, PostgreSQL transaction-local workspace scope helper and verified-context contract
- SQLAlchemy ORM mappings for workspaces, memberships, data sources, import jobs and audit events, aligned with the reviewed schema draft

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/dashboard.py
```

The Streamlit multipage navigation also includes **Get Started**, **Workspace** and **Data Connections** preview pages. These are UI prototypes, not authenticated production workflows.

### Run the API

Start the API in a second terminal:

```bash
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

- Liveness: `GET /healthz`
- Readiness and dependency disclosure: `GET /readyz`
- Platform metadata: `GET /api/v1/meta`
- Onboarding validation preview: `POST /api/v1/onboarding/preview`
- Interactive API docs: `/docs`

Set `ALLOWED_ORIGINS` to a comma-separated list of trusted frontend origins when cross-origin browser access is needed. CORS is disabled when the variable is empty.

The onboarding API validates and returns a normalized brief in the response only. It does not create an account, persist a workspace, save data, or call external services. `DATABASE_URL` is only reported as configured/not configured by the readiness endpoint; no database connection is attempted there.

### Database foundation

The database layer is deliberately lazy: importing the API does not open a connection. Configure `DATABASE_URL` only in a local or isolated development environment when ready to test persistence. Standard `postgresql://` URLs are routed through the installed psycopg 3 driver.

`api.security.workspace.WorkspaceContext` is an immutable server-side context contract. It must only be created after cryptographic identity verification and active-membership authorization; never construct it from an untrusted request's workspace ID. `workspace_transaction` applies PostgreSQL `set_config(..., true)` within the transaction before queries, so the RLS setting is transaction-local. It intentionally refuses to pretend SQLite provides PostgreSQL RLS.

The ORM registry is available from `api.models`. Its five mappings describe the workspace, membership, data-source, import-job and audit-event tables, including tenant-aware uniqueness and the composite import-job/data-source foreign key. The mappings do not create tables or run migrations. `api.repositories.WorkspaceRepository` provides tenant-scoped workspace and data-source reads, data-source creation with an atomic audit event, and bounded import-job listing. Each repository operation applies both explicit workspace predicates and the transaction-local RLS helper.

No API route currently exposes database access, and no migration is run automatically. The PostgreSQL migration remains a reviewed draft; do not point this prototype at production data.

Run the reproducible batch pipeline and tests (including API contracts, database foundation and syntax checks for Streamlit multipage screens):

```bash
python run_analysis.py
pytest -q
```

## Data contract

Replace `data/raw/orders.csv` with an order export containing:

`order_id, order_date, customer_id, product, category, channel, region, quantity, unit_price, unit_cost, discount_pct, status`

The included dataset is synthetic and is intended for demonstration and development. Confirm column semantics, currency, refund handling and customer identity rules before using live business data.

## SaaS workspace architecture

- Architecture and rollout plan: [docs/saas_workspace_architecture.md](docs/saas_workspace_architecture.md)
- PostgreSQL 13+ schema draft: [db/migrations/0001_workspace_foundation.sql](db/migrations/0001_workspace_foundation.sql)
- The draft includes workspace and membership records, data sources, import jobs, audit events, tenant-aware constraints and row-level security policies.
- The migration is committed for review only. It has not been run against any database. RLS requires a trusted backend to set the transaction-local workspace scope after verifying identity and membership, and a restricted database runtime role without table ownership, superuser or BYPASSRLS privileges.

## Workspace authorization foundation

`src/access_control.py` defines the initial workspace domain contract:

- Roles: owner, admin, analyst and viewer
- Permissions: view dashboard, import data, export data, manage members and manage workspace
- Explicit workspace-ID matching to reject cross-workspace access
- Inactive or missing memberships fail closed
- `require_permission` raises an authorization error when a check fails

The policy is framework-independent and covered by unit tests. It is not yet connected to a trusted identity provider, database membership records, Streamlit session state or data queries. Do not treat this policy module by itself as production authentication or tenant isolation. The next implementation stage must bind verified identities to persisted memberships and apply workspace scoping to every read and write.

## Metric definitions

- Net revenue: completed order quantity × unit price after discounts. Refunded and cancelled records are excluded from completed-order KPIs.
- Gross profit: net revenue less recorded product cost.
- Gross margin: gross profit divided by net revenue.
- Repeat customer rate: share of customers with more than one completed order in the selected dataset.
- Cohort retention: customers from a first-purchase month who purchase again in a later month.
- RFM risk score: a heuristic prioritisation signal, not a calibrated probability of churn.

## Trust and limitations

- The demo dataset is synthetic.
- Forecasts are planning baselines, not guarantees.
- RFM risk scores are operational heuristics and must not be presented as validated churn probabilities.
- Uploads are session-scoped and in-memory only.
- The API currently runs in preview mode: authentication, database persistence, workspace membership enforcement and tenant-scoped repositories are not enabled.
- The current Streamlit app remains a single-workspace prototype. Onboarding selections and workspace profile edits are session-only, and the team directory uses sample records. Authentication, invitations, persisted memberships, tenant-scoped persistence, live governed connectors and production data controls are not yet implemented.
