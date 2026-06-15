# STORY-016: Route Quality QA And Seed-Location Evaluation

## User Story

As a product builder, I want repeatable route quality checks so that scoring and generation improve against real locations instead of only synthetic graphs.

## Acceptance Criteria

- Project includes a seed list of test addresses or approximate public locations for urban, suburban, park-adjacent, trail-adjacent, and sparse/rural cases.
- Route search can be run in a repeatable evaluation mode.
- Evaluation output records route count, median latency, scores, warnings, and route geometry artifacts for manual inspection.
- Bad route examples can be captured with reason labels.
- Quality checklist covers repeated segments, awkward loops, major-road exposure, greenway detection, and distance accuracy.
- MVP release requires at least 5 seed locations to return plausible routes or documented limitations.

## Implementation Notes

- Avoid storing private home addresses in fixtures.
- Use public landmarks, hotels, parks, or city centers as seed inputs.
- Generate GeoJSON output for manual map inspection.
- Keep this separate from user-facing feedback controls, which are Phase 4.

## Dependencies

- STORY-010.
- STORY-013.

## Test Notes

- Add deterministic fixture-graph tests to CI.
- Keep live OSM/provider evaluations manual or nightly because they depend on external data and network access.

## Railway Notes

- Do not run live quality evaluation during Railway deploy.
- Use local or CI jobs for deeper route quality checks.
