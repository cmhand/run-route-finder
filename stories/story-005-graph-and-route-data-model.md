# STORY-005: Graph Normalization And Route Data Model

## User Story

As a developer, I want normalized graph and route models so that generation, scoring, API responses, and UI rendering all use the same route facts.

## Acceptance Criteria

- Backend defines typed models for `RouteSearchRequest`, `RouteCandidate`, and `ScoreBreakdown`.
- Graph edges are normalized with distance, OSM way tags, road class, access flags, trail/path indicators, major-road indicator, and geometry.
- Route candidates preserve edge IDs so repeated-edge and cutback detection can be audited.
- Distances are stored in meters and converted to miles only for display.
- Route geometry is returned as GeoJSON `LineString`.
- Warnings are attached to candidates and top-level responses when data is incomplete.

## Implementation Notes

- Use Pydantic models for API contracts.
- Use internal dataclasses or Pydantic models for graph search state if performance is acceptable.
- Keep geometry operations behind utility functions.
- Add stable route IDs generated from route edge sequence hashes.

## Dependencies

- STORY-004.

## Test Notes

- Unit test meters-to-miles formatting separately from data storage.
- Test GeoJSON construction from edge geometries.
- Test repeated edge counting from edge sequences.

## Railway Notes

- Keep response payload size bounded by result limit and geometry simplification config.
