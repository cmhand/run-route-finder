# STORY-013: Interactive Map Inspection

## User Story

As a runner, I want to click a route and inspect it on a map so that I can decide whether it looks runnable before I go.

## Acceptance Criteria

- Map displays the searched location and returned route geometries.
- Selected route is visually distinct from unselected routes.
- Start and endpoint are visible.
- Loop routes show full loop geometry.
- Out-and-back routes display outbound and return distance clearly, even if rendered as one line.
- Map viewport fits selected route and searched location.
- Route list selection and map selection stay synchronized.
- Map colors have sufficient contrast.

## Implementation Notes

- Use Leaflet or MapLibre with OSM-compatible base tiles.
- Keep tile provider configuration explicit and production-safe.
- Render greenway/trail portions differently when segment-level geometry is available; otherwise show percentage in details.
- Use GeoJSON from the API directly.

## Dependencies

- STORY-012.

## Test Notes

- Browser smoke test verifies map renders nonblank and route geometry appears.
- Unit test viewport bounds calculation if implemented locally.

## Railway Notes

- If using external map tiles, document provider terms and any required public token.
- Keep tile tokens frontend-safe only if the provider allows browser exposure.
