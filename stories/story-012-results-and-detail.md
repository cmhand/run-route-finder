# STORY-012: Results List And Route Detail Panel

## User Story

As a runner, I want ranked route cards and a detail panel so that I can compare options quickly and understand the selected route.

## Acceptance Criteria

- Results list displays generated route name, type, one-way distance, total distance, score, and key attributes.
- Route cards show greenway/trail percentage, elevation gain when available, major-road exposure, and estimated crossings when available.
- Each result displays short explanation strings.
- Selecting a result updates the route detail panel and map selection.
- Detail panel shows distance summary, score breakdown, surface/path composition, warnings, and data limitations.
- UI handles 0, 1, and many results without layout breakage.

## Implementation Notes

- Keep cards compact and scannable.
- Use score indicators without implying false precision.
- Show unavailable attributes as "unknown" or omit them with a warning in detail.
- Keep selected route state shared with map.

## Dependencies

- STORY-010.
- STORY-011.

## Test Notes

- Component tests for route card rendering.
- Test selection behavior.
- Test missing optional fields.

## Railway Notes

- No Railway-specific work beyond being included in the frontend build.
