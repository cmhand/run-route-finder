# STORY-010: Route Search API

## User Story

As a frontend client, I want a single route search API so that I can submit an address and preferences and receive ranked route recommendations.

## Acceptance Criteria

- Backend exposes `POST /api/routes/search`.
- Request matches the PRD's `RouteSearchRequest` fields.
- Response includes resolved query location, ranked routes, and top-level warnings.
- API validates units, enum values, distance bounds, result limit, and radius bounds.
- API returns structured errors for:
  - invalid request
  - address not found
  - geocoding unavailable
  - network loading failure
  - no runnable network nearby
  - no routes matched filters
  - route generation timeout
- Endpoint returns initial MVP results within 10 seconds for typical urban/suburban searches.

## Implementation Notes

- Orchestrate geocoding, network loading, candidate generation, scoring, deduplication, and response shaping.
- Use request IDs for tracing.
- Use server-side defaults so frontend requests can be compact.
- Consider an internal route-search service class to keep FastAPI route handlers thin.

## Dependencies

- STORY-003.
- STORY-004.
- STORY-006.
- STORY-007.
- STORY-009.

## Test Notes

- Add API contract tests with mocked services.
- Add one local integration test using a fixture graph.
- Test error response schema and status codes.

## Railway Notes

- Endpoint must respect platform request timeouts.
- Set worker count conservatively because geospatial search can be CPU and memory intensive.
