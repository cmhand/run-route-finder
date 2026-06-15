# STORY-015: Observability, Performance Caps, And Metrics

## User Story

As an operator, I want useful logs and bounded runtime behavior so that Railway deployments remain reliable and route quality can improve over time.

## Acceptance Criteria

- Backend emits structured logs with request ID, route search duration, geocoding duration, network loading duration, candidate generation duration, graph size, candidate count, returned count, and error code.
- Logs redact or round precise locations and never include raw address text in production.
- Route generation has configurable caps for radius, graph nodes, graph edges, expansion count, candidates generated, response result count, and total request duration.
- `/healthz` distinguishes basic app health from optional provider readiness.
- Basic product metrics can be emitted without storing precise addresses.
- Performance budget targets are documented and tested where practical.

## Implementation Notes

- Use standard JSON logs in production.
- Track timing with a small internal context object.
- Add metric hooks that can later be wired to Railway logs, OpenTelemetry, or a hosted analytics provider.
- Start with server logs, not a full analytics stack.

## Dependencies

- STORY-010.

## Test Notes

- Test redaction helpers.
- Test timeout and cap behavior with synthetic graph generation.
- Test `/healthz`.

## Railway Notes

- Use Railway log drains or built-in logs for MVP.
- Keep memory and CPU usage visible in deployment notes.
