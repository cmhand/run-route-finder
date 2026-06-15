# STORY-009: Configurable Route Scoring And Explanations

## User Story

As a runner, I want routes ranked by my preferences and explained clearly so that I can choose a route with confidence.

## Acceptance Criteria

- Each route receives a score from 0 to 100.
- Initial score weights match the PRD:
  - distance fit: 25%
  - no-cutback quality: 20%
  - greenway/trail/path percentage: 20%
  - road safety proxy: 15%
  - route simplicity: 10%
  - elevation fit: 5%
  - start proximity: 5%
- Hard filters remove unacceptable routes before scoring.
- Soft preferences influence ranking without hiding all alternatives.
- Each result includes a `scoreBreakdown` and concise explanation strings.
- Missing elevation or greenway data degrades gracefully and adds warnings.
- Scoring formula and weights are covered by unit tests.

## Implementation Notes

- Keep scoring in a pure service that takes candidate facts and request preferences.
- Normalize each score component to 0-100 before weighting.
- Keep explanation generation deterministic and short.
- Log score breakdowns in debug mode only, with redacted location context.

## Dependencies

- STORY-005.

## Test Notes

- Test perfect distance fit, under-distance filtering, over-distance penalty, major-road penalty, trail preference, trail requirement, elevation missing, and start proximity.
- Add snapshot-style tests for explanation strings.

## Railway Notes

- Make weights configurable via environment to tune behavior without image rebuild when possible.
