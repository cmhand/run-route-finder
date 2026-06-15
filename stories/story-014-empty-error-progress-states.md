# STORY-014: Empty, Error, Progress, And Limitation States

## User Story

As a runner, I want clear feedback during failed, slow, or overly strict searches so that I know how to adjust and try again.

## Acceptance Criteria

- Search shows progress while geocoding, loading network data, generating routes, and scoring.
- Invalid address errors are clear and recoverable.
- Provider/API failures are distinguishable from no matching routes.
- Empty results explain likely causes.
- Empty results offer one-click relaxations:
  - reduce minimum distance
  - expand search radius
  - switch greenway from require to prefer
  - allow out-and-back routes
- Data limitation warnings are visible without overwhelming successful results.
- Route generation timeout produces a friendly message and suggests narrower or broader adjustments as appropriate.

## Implementation Notes

- The first API may be synchronous; frontend can still show a single progress state.
- If later moved to async jobs, preserve the same UI state model.
- Use backend error codes to drive frontend messages.
- Do not claim sidewalk, safety, lighting, or traffic certainty beyond available data.

## Dependencies

- STORY-010.
- STORY-011.

## Test Notes

- Mock API states for geocoding failure, network failure, no routes, timeout, and success with warnings.
- Test one-click relaxation modifies filters and re-submits or prepares the next search.

## Railway Notes

- Error messages should not expose provider secrets, stack traces, or raw Overpass query internals in production.
