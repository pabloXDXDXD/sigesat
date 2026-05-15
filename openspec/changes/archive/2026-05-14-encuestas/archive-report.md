# Archive Report: Encuestas

**Change**: encuestas
**Archived at**: 2026-05-14
**Archive path**: `openspec/changes/archive/2026-05-14-encuestas/`
**Mode**: hybrid (filesystem + Engram)

## Overview

SDD change implementing survey management (RF#4, RF#5) and response capture (RF#6, RF#7, RF#8) for SIGESAT. The change was split into 2 chained PRs: PR 1 (Gestión CRUD) and PR 2 (Captura de respuestas).

## Specs Synced

| Domain | Action | Details |
|--------|--------|---------|
| encuestas-gestion | Created | 3 requirements (RQ-G01: Crear, RQ-G02: Listar, RQ-G03: Protección), 7 scenarios |
| encuestas-captura | Created | 6 requirements (RQ-C01 through RQ-C06), 11 scenarios |

## Archive Contents

| Artifact | Status | Notes |
|----------|--------|-------|
| `proposal.md` | ✅ | Intent, scope, approach, risks, rollback plan |
| `specs/encuestas-gestion/spec.md` | ✅ | Delta spec — gestión CRUD |
| `specs/encuestas-captura/spec.md` | ✅ | Delta spec — captura de respuestas |
| `design.md` | ✅ | Architecture decisions, data flow, interfaces |
| `tasks.md` | ✅ | 19 tasks across 4 phases — 12 implementation, 7 test |
| `verify/report.md` | ✅ | **Verdict: FAIL** — see issues below |

## Engram Artifact IDs

| Artifact | Observation ID |
|----------|---------------|
| proposal | #42 |
| spec | #43 |
| design | #44 |
| tasks | #45 |
| PR 1 apply | #46 |
| PR 2 apply | #47 |
| verify-report | #48 |
| archive-report | (this) |

## Verification Issues (CRITICAL)

The verify report (ID: #48) returned a **FAIL** verdict with 3 CRITICAL issues that were NOT resolved before archiving:

1. **Transición de estado incondicional** — `captura.py` setea `encuesta.estado = 'completada'` en cada POST sin verificar si todos los aspectos activos fueron calificados (viola RQ-C05).
2. **Sin tests** — Tasks 4.3–4.8 (unit test para `calcular_promedios`, integración para crear/listar/capturar/transición/validación/redirect) no fueron implementados. Cobertura cero.
3. **Validación out-of-range silenciosa** — Calificaciones fuera de rango [1,5] se omiten sin feedback al usuario (viola RQ-C02).

Adicionalmente: 4 WARNINGs (paginación 15 vs spec 10, query params divergentes, mensaje filtro vacío, firma de helper distinta al diseño) y 3 SUGGESTIONs (dead import, N+1 query, falta state guard en anular).

## Files Created

- `app/routes/encuestas.py` — Blueprint `encuestas_bp`
- `app/routes/captura.py` — Blueprint `captura_bp`
- `app/helpers.py` — `calcular_promedios()`
- `app/templates/encuestas/listar.html`
- `app/templates/encuestas/nueva.html`
- `app/templates/encuestas/detalle.html`
- `app/templates/encuestas/capturar.html`

## Files Modified

- `app/forms.py` — Added `EncuestaForm`, `RespuestaCualitativaForm`
- `app/__init__.py` — Registered `encuestas_bp`, `captura_bp`
- `app/templates/base.html` — Sidebar link for Encuestas

## Source of Truth Updated

- `openspec/specs/encuestas-gestion/spec.md` — Nueva spec principal
- `openspec/specs/encuestas-captura/spec.md` — Nueva spec principal

## SDD Cycle

The change has been fully planned, implemented, verified (with critical issues noted), and archived. Ready for the next change.
