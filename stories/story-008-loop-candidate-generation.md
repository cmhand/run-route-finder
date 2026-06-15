# STORY-008: Loop Candidate Generation

## User Story

As a runner, I want loop route options so that I can start and finish near the same location without simply retracing my path.

## Acceptance Criteria

- Search supports `routeType = loop` and loop candidates under `routeType = any`.
- Loop candidates start and end within configured proximity of the start node or address.
- Loop candidates avoid repeated edges.
- Loop candidates respect target and maximum total distance settings.
- Tiny awkward block loops are penalized or filtered unless they match a short target distance.
- Loop routes return loop distance, total distance, geometry, score, and warnings.

## Implementation Notes

- Implement after one-way and out-and-back are stable.
- Candidate approaches:
  - find outbound paths and alternate return paths with low edge overlap
  - use cycle basis or bounded simple cycle search near the start
  - generate pairs of paths between start and endpoint with minimal shared edges
- Penalize high overlap, excessive turns, very small enclosed area, and major-road exposure.
- Treat lollipop or hybrid shapes as warnings or future enhancement unless naturally produced.

## Dependencies

- STORY-006.
- STORY-009.

## Test Notes

- Fixture graph with a clean loop.
- Fixture graph where only out-and-back exists and loop should not be returned.
- Fixture graph with repeated-edge pseudo-loop that should be rejected.
- Test distance window behavior.

## Railway Notes

- Keep loop generation behind stricter expansion caps than one-way generation.
- Consider returning one-way/out-and-back results first if loop generation is slow in a later async version.
