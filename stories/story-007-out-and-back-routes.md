# STORY-007: Out-And-Back Route Support

## User Story

As a runner, I want out-and-back route options so that I can run a simple outbound path and return along the same route.

## Acceptance Criteria

- Search supports `routeType = out_and_back` and `routeType = any`.
- Out-and-back candidates are built from valid no-cutback outbound paths.
- Response reports one-way distance and there-and-back total distance separately.
- Return leg repetition is not treated as an outbound cutback.
- Map geometry can represent outbound and return legs distinctly when useful.
- Results explain the outbound quality, total distance, and route simplicity.

## Implementation Notes

- Reuse one-way candidate generation and wrap eligible candidates as out-and-back options.
- Total distance should usually be `oneWayDistanceMeters * 2`, with optional connector distance included if used.
- Candidate type should be explicit: `out_and_back`.
- Return geometry can initially reuse outbound geometry in reverse; frontend can render a single line with directional markers later.

## Dependencies

- STORY-006.
- STORY-009.

## Test Notes

- Test total distance calculation.
- Test no outbound repeated edges but allowed return retrace.
- Test route type filtering for `any`, `one_way`, and `out_and_back`.

## Railway Notes

- Out-and-back support is computationally cheap because it reuses outbound generation.
