# STORY-011: Route Finder UI Shell And Controls

## User Story

As a runner, I want the first screen to be the route finder so that I can immediately enter an address and tune route preferences.

## Acceptance Criteria

- App opens directly to the route finder experience, not a marketing page.
- UI includes address input and route preference controls:
  - search radius
  - minimum one-way distance
  - target total distance
  - route type segmented control
  - greenway/trail preference
  - avoid major roads toggle
  - elevation preference
- Controls have sensible defaults matching the recommended MVP scenario.
- Submitting the form calls `POST /api/routes/search`.
- Form state is preserved after a search.
- Layout works on desktop and mobile.
- Controls are keyboard accessible and labeled.

## Implementation Notes

- Use React + TypeScript.
- Use a lightweight state approach at first: component state plus a small API client.
- Use miles in UI and convert to meters at API boundary.
- Keep results and map visible in the primary workflow.
- Do not require user accounts or saved preferences for MVP.

## Dependencies

- STORY-001.
- STORY-010.

## Test Notes

- Component tests for unit conversion and request payload building.
- Playwright smoke test for entering an address, changing filters, and submitting.

## Railway Notes

- Production frontend build is generated during Docker build and served by FastAPI.
