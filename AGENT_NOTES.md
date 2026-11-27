# AGENT_NOTES.md — Whitfield Warehouse Management System (WMS)

## 1. Purpose & Intent
Whitfield WMS is a multi-tenant, bicoastal warehouse operations and seller visibility platform spanning two fulfillment hubs (`RNO` Reno, NV and `CMH` Columbus, OH). It provides:
- An append-only double-entry inventory ledger (`inventory_movements`) and projected balances (`inventory_balances`) across states (`AVAILABLE`, `RESERVED`, `DAMAGED`, `QUARANTINED`, `RETURN_INSPECTION`, `IN_TRANSIT`, `SHIPPED`).
- Concurrency-safe order reservation using PostgreSQL row locking (`SELECT ... FOR UPDATE`).
- RBAC across 5 primary personas (`ADMINISTRATOR`, `WAREHOUSE_MANAGER`, `RECEIVER`, `PICKER_PACKER`, `SELLER`) plus `SERVICE_ACCOUNT`, with seller-tenant and warehouse scoping enforced via JWT claims (`seller_ids`, `warehouse_ids`, `seller_id`, `warehouse_id`).
- Core operational workflows: Inbound Receiving (+ voice-assisted draft intake & duplicate reference override), Order Ingestion & Reservation, Pick Tasks & Packing/Shipping, Inter-Warehouse Transfers (+ discrepancy resolution), Customer Returns (+ inspection & disposition), Opening Inventory Migration (staging, validation, approval, apply, reconciliation), Transactional Outbox + HMAC-signed Webhooks (outbound + inbound replay-protected), Background SLA/Expiry/Outbox workers, Read-only AI Copilot (Gemini) + FastMCP server (`/mcp`), and React 19 / TanStack Start / Vite frontend.

## 2. Repository Structure & Fixes Applied
- `backend/` — FastAPI + SQLAlchemy 2.0 asyncpg + Alembic (psycopg sync)
  - `main.py` — ASGI entrypoint, lifespan, middleware, health routes (`/`, `/health/live`, `/health/ready`, `/health/status`, `/api/v1/health/*`), `/api/*`, and single `/mcp/*` mount.
  - `common/` — `auth.py`, `logger.py` (fixed stream handler attachment & Windows rollover `PermissionError` guard), `pagination.py`, `pinned_webhook_transport.py`, `rate_limit.py`, `request_id.py`, `warehouse_scope.py` (added `assert_scoped_record_access`), `webhook_signer.py`, `webhook_url.py`.
  - `core/database/` — `migrations/versions/` now contains `15` Alembic revisions (head `j0k1l2m3n4o5`): populated `3a78cc63e38a_initial_schema.py` (11 initial tables) and added `j0k1l2m3n4o5_webhook_tables.py` (`webhook_subscriptions`, `webhook_deliveries`) so `alembic upgrade head --sql` creates all 44 tables cleanly (`43` ORM tables + `alembic_version`).
  - `core/controllers/`, `core/cruds/`, `core/apis/`, `core/services/`, `mcp_server/` — Fixed RBAC/multi-tenant/multi-warehouse scoping (`assert_scoped_record_access`, multi-ID `seller_ids`/`warehouse_ids` filtering in transfers/returns/receiving/inventory/orders/fulfillment/reporting/AI/MCP/webhooks), fixed state-machine & quantity integrity in order cancellation, pick completion, shipment creation, transfer approval/receipt/discrepancy, return inspection/disposition, fixed AI safety guardrail evaluation ordering (`AISafetyGuard` runs before `_ensure_ai_provider_available`) + refusal response schemas across exception summary and draft recommendation, and added webhook outbox event synonym matching (`_EVENT_SYNONYM_GROUPS`).
  - `cli/main.py` + `requirements.txt` / `pyproject.toml` — Upgraded `typer>=0.15.2,<1.0` (`0.29.3` installed in `.venv`) for Click 8.4 compatibility.
  - `tests/unit/` — `22` test files (`148` collected items, including 8 regression tests in `tests/unit/test_audit_regressions.py`).
- `frontend/` — React 19 + TypeScript 5.8 + Vite 8 + TanStack Start/Router + Nitro + TanStack Query + TailwindCSS v4
  - Fixed `/health/status` routing (`getOperationalStatusReportApi`), configurable proxy target (`vite.config.ts`, `src/server.ts`), `DROP_OFF_TICKET` receiving source type & controlled select/override UUID input (`receipts/index.tsx`, `receipts/$id.tsx`), `"0.00"` string truthiness bug + `RESTOCKED` disposition (`returns/$id.tsx`), webhook secret/clipboard/dialog/event list (`WebhookIntegrationsPanel.tsx`), AI category alignment & voice dock tab clearing (`AiAuditPanel.tsx`, `AiAssistant.tsx`), and removed stale Alembic / fabricated demo fallbacks (`ControlledLaunchPanel.tsx`, `admin.tsx`).
  - `e2e/` — `13` Playwright + `@axe-core/playwright` spec files (`134` tests total, including 6 in `e2e/audit-regressions.spec.ts`).

## 3. Main End-to-End Flows
1. **Authentication & RBAC Scoping**: `POST /api/v1/auth/login` -> JWT + SHA256 rotating refresh token -> `get_warehouse_scope` -> multi-ID seller/warehouse isolation -> refresh / logout (`token_version` bump) / seller signup + approval.
2. **Inbound Receiving**: `POST /api/v1/receipts` (`CARRIER_TRACKING`, `DROP_OFF_TICKET`, `SUPPLIER_MANIFEST`) -> lines upsert -> optional voice draft -> complete -> `InventoryMovement` + `InventoryBalance` + outbox.
3. **Order -> Reserve -> Pick -> Ship**: `POST /api/v1/orders` -> `SELECT FOR UPDATE` reserve -> pick task -> short/pick validation -> shipment deduction + reservation fulfillment.
4. **Inter-Warehouse Transfers**: Create -> `PENDING_APPROVAL` SoD approve -> dispatch (`AVAILABLE` -> `IN_TRANSIT`) -> destination receive + variance / discrepancy -> `DISCREPANCY_REVIEW` resolve.
5. **Customer Returns**: Create -> receive (`RETURN_INSPECTION`) -> inspect & bounded disposition (`RESTOCKED`/`AVAILABLE`, `DAMAGED`, `QUARANTINED`, `SCRAPPED`, `REJECTED`).
6. **Opening Inventory Migration**: Batch stage (CSV/XLSX/rows) -> validate -> approve -> apply -> reconcile.
7. **Outbox & Webhooks**: Transactional `outbox_events` + leased dispatcher + synonym matching (`order.allocated` <-> `ORDER_RESERVED`, `shipment.shipped` <-> `SHIPMENT_DISPATCHED`, etc.) + HMAC verification & inbound replay prevention.
8. **AI Copilot & FastMCP**: Read-only queries (`/api/v1/ai/*`) & `/mcp` + `/mcp/call` enforce safety guardrails and scoped tenant/warehouse isolation.

## 4. Exact Install, Run & Test Commands (Verified)
- **Backend Install (into `.venv`)**:
  - `c:\Partition\SERIOUS PROJECTS\WMS\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt -r backend/requirements-dev.txt`
- **Backend Safe Offline Env Override (never use `backend/.env` remote Supabase for local tests)**:
  ```powershell
  Set-Location "c:\Partition\SERIOUS PROJECTS\WMS\backend"
  $env:DATABASE_URL="postgresql+asyncpg://warehouse_app:wrong@127.0.0.1:5999/warehouse_ops"
  $env:MIGRATION_DATABASE_URL="postgresql+psycopg://warehouse_app:wrong@127.0.0.1:5999/warehouse_ops"
  $env:APP_ENV="test"
  ```
- **Backend Static Checks, CLI, Secret Audit & Offline Migration Check**:
  - `python -m mypy --explicit-package-bases --ignore-missing-imports main.py common core cli tools mcp_server` -> `Success: no issues found in 160 source files`
  - `python -m ruff check .` -> `All checks passed!`
  - `..\.venv\Scripts\python.exe -m compileall -q main.py common core cli tools tests mcp_server` -> exit 0
  - `..\.venv\Scripts\python.exe -m cli.main --help` -> exit 0
  - `..\.venv\Scripts\python.exe tools/audit_frontend_secrets.py` -> exit 0
  - `..\.venv\Scripts\alembic upgrade head --sql` -> offline SQL covers all 44 tables (`43` ORM + `alembic_version`)
- **Backend Pytest**:
  - `..\.venv\Scripts\python.exe -m pytest -v` -> `105 passed, 43 skipped in 577.14s` (`43` DB-backed tests across `test_background_jobs`, `test_mcp_tools`, `test_outbox_flows`, `test_system_flaw_fixes`, `test_voice_receiving_flows`, `test_webhook_flows` skip cleanly when local PostgreSQL is unavailable).
  - Run DB-backed unit suite once a local PostgreSQL 16+ database is provisioned and pointed to via `DATABASE_URL` / `MIGRATION_DATABASE_URL`: `alembic upgrade head && python -m pytest -v`.
- **Frontend Check, Build & E2E**:
  ```powershell
  Set-Location "c:\Partition\SERIOUS PROJECTS\WMS\frontend"
  npm run typecheck
  npm run typecheck:e2e
  npm run lint
  npm run build
  npx playwright test --reporter=list
  ```
  - Observed result: all 5 commands exited 0; Playwright reported `134 passed (2.6m)` (against mocked `/api/v1/*` API responses).

## 5. Assumptions & Environment Boundaries
- Never connect to or mutate the remote Supabase database configured in `backend/.env`.
- Local PostgreSQL 18 on `localhost:5432` requires non-default credentials not present in the workspace, and Docker is unavailable; therefore DB-dependent `pytest` tests and live-API scripts in `backend/tests/e2e/` cannot execute against a live DB here without violating credential/access boundaries.
- Live AI/voice providers (`GEMINI_API_KEY`, `DEEPGRAM_API_KEY`, `SARVAM_API_KEY`) are not configured offline, so live external provider calls were not executed.
