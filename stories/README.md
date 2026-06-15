# Running Route Finder Backlog

This backlog turns `PRD.md` into implementation-ready work for a Railway-friendly MVP.

## Recommended MVP Architecture

- Single deployable Railway service.
- Dockerized app for predictable geospatial dependencies.
- FastAPI backend for route search, geocoding, graph loading, route generation, scoring, and static file serving.
- React + Vite frontend built into static assets and served by FastAPI in production.
- OpenStreetMap data loaded on demand through OSMnx or Overpass-backed extraction for MVP.
- NetworkX route generation and scoring in-process for the first version.
- Optional Redis cache later; start with filesystem/in-memory caching so the first Railway deploy has no database requirement.

## Story Index

| ID | Story | Status | Phase |
| --- | --- | --- | --- |
| STORY-001 | [Railway-ready application scaffold](story-001-railway-ready-scaffold.md) | Ready | Foundation |
| STORY-002 | [Configuration, secrets, and environment model](story-002-configuration-and-environments.md) | Ready | Foundation |
| STORY-003 | [Address geocoding service](story-003-address-geocoding.md) | Ready | Route Search |
| STORY-004 | [Nearby runnable network loading](story-004-runnable-network-loading.md) | Ready | Route Engine |
| STORY-005 | [Graph normalization and route data model](story-005-graph-and-route-data-model.md) | Ready | Route Engine |
| STORY-006 | [No-cutback one-way route generation](story-006-one-way-no-cutback-generation.md) | Ready | Route Engine |
| STORY-007 | [Out-and-back route support](story-007-out-and-back-routes.md) | Ready | Route Engine |
| STORY-008 | [Loop candidate generation](story-008-loop-candidate-generation.md) | Ready | Route Engine |
| STORY-009 | [Configurable route scoring and explanations](story-009-route-scoring.md) | Ready | Ranking |
| STORY-010 | [Route search API](story-010-route-search-api.md) | Ready | API |
| STORY-011 | [Route finder UI shell and controls](story-011-route-finder-ui.md) | Ready | Frontend |
| STORY-012 | [Results list and route detail panel](story-012-results-and-detail.md) | Ready | Frontend |
| STORY-013 | [Interactive map inspection](story-013-map-inspection.md) | Ready | Frontend |
| STORY-014 | [Empty, error, progress, and limitation states](story-014-empty-error-progress-states.md) | Ready | UX Quality |
| STORY-015 | [Observability, performance caps, and metrics](story-015-observability-and-performance.md) | Ready | Operations |
| STORY-016 | [Route quality QA and seed-location evaluation](story-016-route-quality-qa.md) | Ready | Validation |
| STORY-017 | [Production deployment hardening on Railway](story-017-railway-production-hardening.md) | Ready | Deployment |

## MVP Release Slices

### Slice 1: Algorithm Prototype

Build stories 001-006, 009, and enough of 010 to call the engine locally. This proves address-to-ranked-candidates from the command line or API.

### Slice 2: Web MVP

Build stories 010-014. This proves a usable browser experience with list, map, details, empty states, and clear warnings.

### Slice 3: Quality And Deployability

Build stories 015-017, then iterate on 008 and 016 with real seed locations. This makes the app deployable, inspectable, and tunable.

## Suggested Story Definition Of Done

- Acceptance criteria pass locally.
- Unit tests or focused integration tests cover the primary behavior.
- Errors are visible to the caller or user in plain language.
- Route search latency and candidate counts are bounded.
- No precise address or coordinate is logged unless intentionally redacted or rounded.
- Railway deployment remains a single-command or Git-triggered deploy.
