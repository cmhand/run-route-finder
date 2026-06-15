# STORY-017: Production Deployment Hardening On Railway

## User Story

As an operator, I want the MVP hardened for Railway deployment so that users can access the route finder reliably from a public URL.

## Acceptance Criteria

- Railway deploy uses the repository Dockerfile.
- App binds to `$PORT` and passes Railway health checks.
- Production environment variables are documented and validated.
- CORS, allowed hosts, and frontend API base URL are production-safe.
- Static frontend caching is configured.
- Request timeout and route generation caps are suitable for Railway instance size.
- Deployment README includes setup, variables, custom domain, rollback, and troubleshooting steps.
- App has a smoke test checklist for every deploy.

## Implementation Notes

- Add `railway.json` only if needed; Railway can often infer Dockerfile usage.
- Make Docker image as slim as practical after geospatial dependencies are installed.
- Use a non-root container user when feasible.
- Add graceful shutdown handling so in-flight requests stop cleanly.

## Dependencies

- STORY-001.
- STORY-010.
- STORY-015.

## Test Notes

- Build Docker image locally.
- Run container with production-like env.
- Run smoke tests against local container:
  - `/healthz`
  - frontend root route
  - route search with mocked or fixture mode

## Railway Notes

- Start with one service and no database.
- Add Redis or a volume only if graph cache misses make the deployed app too slow.
- Keep provider API keys in Railway variables, never in source.
