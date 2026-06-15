# STORY-006: No-Cutback One-Way Route Generation

## User Story

As a runner, I want to find a route where I can run at least my minimum one-way distance without cutting back on myself.

## Acceptance Criteria

- Route engine snaps the resolved coordinate to one or more nearby runnable start nodes.
- Engine generates simple outbound paths that do not repeat graph edges.
- Engine avoids immediate edge reversals before the route endpoint.
- Engine filters out candidates below `minOneWayDistanceMeters`.
- Engine respects maximum outbound and total distance caps.
- Engine deduplicates visually or structurally similar candidates.
- Returned candidates include outbound distance, total distance, repeated edge count, cutback penalty, geometry, and warnings.

## Implementation Notes

- Use bounded DFS, best-first expansion, or k-shortest path variants tuned for simple paths.
- Expand from multiple start nodes within a short connector distance so the app can find nearby routes without forcing an exact driveway start.
- Prune paths that exceed distance caps, enter forbidden roads, or create short spur returns.
- Deduplicate by edge overlap ratio and endpoint proximity.
- Keep algorithm caps configurable to protect Railway CPU.

## Dependencies

- STORY-005.

## Test Notes

- Use fixture graphs for:
  - valid one-way segment
  - repeated edge rejection
  - immediate reversal rejection
  - insufficient distance
  - duplicate candidate collapse
- Include a performance test with a synthetic dense graph and strict expansion caps.

## Railway Notes

- Enforce request-level timeout and candidate expansion limit.
- Log redacted search shape metadata: radius, graph size, candidates generated, candidates returned, and duration.
