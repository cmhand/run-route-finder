# Detailed Implementation Checklist

This checklist is ordered for building a real MVP from the PRD while keeping deployment simple on Railway.

## 0. Product And Technical Decisions

- [ ] Confirm MVP route types for first release: `any`, `one_way`, `out_and_back`; defer `loop` if quality is not good enough.
- [ ] Decide whether routes may start from a nearby runnable node instead of exactly at the entered address.
- [ ] Choose production geocoding provider and document terms, rate limits, and key setup.
- [ ] Choose map tile provider and document production terms.
- [ ] Confirm distance defaults:
  - [ ] search radius: 2 miles
  - [ ] minimum one-way distance: 1 mile
  - [ ] target total distance: optional
  - [ ] result limit: 10
- [ ] Define maximum search caps for Railway:
  - [ ] max search radius
  - [ ] max graph nodes
  - [ ] max graph edges
  - [ ] max expansion count
  - [ ] max candidates generated
  - [ ] max request duration

## 1. Repository Scaffold

- [ ] Create `backend/` Python project.
- [ ] Create `frontend/` React + TypeScript + Vite project.
- [ ] Add root README with local development and deployment guide.
- [ ] Add `.env.example`.
- [ ] Add `.gitignore`.
- [ ] Add Dockerfile with:
  - [ ] frontend build stage
  - [ ] backend dependency install stage
  - [ ] runtime stage
  - [ ] `$PORT` binding
  - [ ] frontend static file copy
- [ ] Add backend app entrypoint.
- [ ] Add frontend API client shell.
- [ ] Add `/healthz`.
- [ ] Add `/api/version`.

## 2. Backend Configuration

- [ ] Implement typed settings.
- [ ] Validate required provider keys in production.
- [ ] Add route defaults.
- [ ] Add scoring weight config.
- [ ] Add graph and route generation caps.
- [ ] Add logging config.
- [ ] Add production-safe CORS and allowed hosts.
- [ ] Add tests for config parsing and invalid settings.

## 3. API Contracts And Models

- [ ] Define request enums:
  - [ ] route type
  - [ ] greenway preference
  - [ ] elevation preference
- [ ] Define `RouteSearchRequest`.
- [ ] Define `RouteSearchResponse`.
- [ ] Define `RouteCandidate`.
- [ ] Define `ScoreBreakdown`.
- [ ] Define structured error response.
- [ ] Define route warning model.
- [ ] Add OpenAPI examples matching the PRD.
- [ ] Add model validation tests.

## 4. Geocoding

- [ ] Implement provider interface.
- [ ] Implement selected provider client.
- [ ] Add timeout handling.
- [ ] Add normalized address cache.
- [ ] Add ambiguous result handling.
- [ ] Add not-found handling.
- [ ] Add provider-unavailable handling.
- [ ] Redact address text in production logs.
- [ ] Add mocked unit tests.
- [ ] Add optional live integration test.

## 5. OSM Network Loading

- [ ] Implement runnable OSM tag filter.
- [ ] Include residential, service-accessible, footway, path, trail, pedestrian, cycleway-accessible, park path, and greenway-like segments.
- [ ] Exclude or penalize motorway, trunk, private, restricted, and unsafe major roads.
- [ ] Load graph around coordinate and radius.
- [ ] Snap coordinate to nearby runnable nodes.
- [ ] Add graph cache keyed by rounded coordinate and radius.
- [ ] Add graph metadata and warnings.
- [ ] Enforce timeout and graph size caps.
- [ ] Add fixture graph loader for tests.
- [ ] Add OSM tag filter tests.

## 6. Graph Normalization

- [ ] Normalize edge distance in meters.
- [ ] Preserve edge IDs and OSM way IDs.
- [ ] Normalize road class.
- [ ] Detect trail/path/greenway-like edges.
- [ ] Detect major-road exposure.
- [ ] Preserve or create edge geometry.
- [ ] Add helper to merge edge geometries into route GeoJSON.
- [ ] Add helper to calculate route attributes:
  - [ ] one-way distance
  - [ ] total distance
  - [ ] trail/path percentage
  - [ ] greenway percentage when known
  - [ ] major-road percentage
  - [ ] estimated crossings when available
  - [ ] elevation gain when available
  - [ ] turn count or simplicity proxy
- [ ] Add unit tests for route geometry and attributes.

## 7. One-Way Route Generation

- [ ] Select start nodes near resolved coordinate.
- [ ] Implement bounded path expansion.
- [ ] Prevent repeated edges.
- [ ] Prevent immediate reversals before endpoint.
- [ ] Detect and penalize short spurs.
- [ ] Stop expansion at configured distance limits.
- [ ] Filter below minimum one-way distance.
- [ ] Generate stable candidate IDs.
- [ ] Deduplicate by edge overlap and endpoint proximity.
- [ ] Return top unscored candidate pool.
- [ ] Add fixture tests for valid and invalid route shapes.
- [ ] Add dense graph cap test.

## 8. Out-And-Back Generation

- [ ] Wrap valid one-way routes as out-and-back candidates.
- [ ] Calculate there-and-back distance.
- [ ] Preserve outbound distance separately.
- [ ] Mark return repetition as allowed.
- [ ] Add explanation inputs for simple outbound return.
- [ ] Add route type filtering tests.

## 9. Loop Generation

- [ ] Prototype loop generation strategy.
- [ ] Generate loop candidates near start node.
- [ ] Avoid repeated edges.
- [ ] Enforce target and maximum total distance.
- [ ] Penalize tiny awkward block loops.
- [ ] Penalize high overlap and excessive turns.
- [ ] Add loop-specific warnings.
- [ ] Add fixture tests.
- [ ] Decide whether loop quality is good enough for MVP or should remain behind `routeType = loop` beta behavior.

## 10. Scoring And Filtering

- [ ] Implement hard filters:
  - [ ] minimum one-way distance
  - [ ] maximum total distance
  - [ ] route type
  - [ ] required greenway/trail percentage
  - [ ] start proximity
  - [ ] major-road exclusion when configured
- [ ] Implement score components:
  - [ ] distance fit
  - [ ] no-cutback quality
  - [ ] greenway/trail/path percentage
  - [ ] road safety proxy
  - [ ] route simplicity
  - [ ] elevation fit
  - [ ] start proximity
- [ ] Apply weighted score.
- [ ] Generate explanation strings.
- [ ] Attach score breakdown.
- [ ] Sort and limit results.
- [ ] Add scoring unit tests.
- [ ] Add explanation tests.

## 11. Route Search API

- [ ] Implement `POST /api/routes/search`.
- [ ] Validate request payload.
- [ ] Apply defaults.
- [ ] Geocode address.
- [ ] Load nearby graph.
- [ ] Generate candidates by route type.
- [ ] Score candidates.
- [ ] Deduplicate final result set.
- [ ] Return GeoJSON route geometries.
- [ ] Return top-level warnings.
- [ ] Return structured errors.
- [ ] Add API contract tests.
- [ ] Add fixture integration test.

## 12. Frontend Route Finder

- [ ] Build main route finder layout.
- [ ] Add address input.
- [ ] Add search radius control.
- [ ] Add minimum one-way distance control.
- [ ] Add target total distance control.
- [ ] Add route type segmented control.
- [ ] Add greenway/trail preference control.
- [ ] Add avoid major roads toggle.
- [ ] Add elevation preference control.
- [ ] Convert miles to meters in request.
- [ ] Preserve form state after search.
- [ ] Add responsive layout.
- [ ] Add keyboard-accessible labels and focus states.

## 13. Results And Details UI

- [ ] Render route cards.
- [ ] Show generated name.
- [ ] Show route type.
- [ ] Show one-way distance.
- [ ] Show total distance.
- [ ] Show score.
- [ ] Show trail/greenway percentage.
- [ ] Show major-road exposure.
- [ ] Show elevation gain when available.
- [ ] Show estimated crossings when available.
- [ ] Show explanation strings.
- [ ] Add selected route state.
- [ ] Build route detail panel.
- [ ] Show score breakdown.
- [ ] Show warnings and data limitations.
- [ ] Test missing optional fields.

## 14. Map UI

- [ ] Choose Leaflet or MapLibre.
- [ ] Configure base tile provider.
- [ ] Render searched location marker.
- [ ] Render route geometries.
- [ ] Style selected and unselected routes.
- [ ] Show start and endpoint markers.
- [ ] Fit viewport to selected route.
- [ ] Synchronize route card selection with map route selection.
- [ ] Add accessible color palette.
- [ ] Add browser smoke test for nonblank map and visible route geometry.

## 15. Empty, Error, And Progress States

- [ ] Show loading state during search.
- [ ] Show invalid address error.
- [ ] Show geocoding provider failure.
- [ ] Show network loading failure.
- [ ] Show no runnable network nearby.
- [ ] Show no matching routes.
- [ ] Show timeout message.
- [ ] Add one-click filter relaxations.
- [ ] Add successful-results warnings area.
- [ ] Add tests for each API state.

## 16. Observability And Privacy

- [ ] Add request ID middleware.
- [ ] Add structured JSON logs.
- [ ] Add timing spans for geocoding, network loading, generation, scoring, and response shaping.
- [ ] Redact address text.
- [ ] Round coordinates in production logs.
- [ ] Log graph size and candidate counts.
- [ ] Log structured error codes.
- [ ] Add `/healthz` readiness details.
- [ ] Document privacy stance: no saved searches for MVP.

## 17. Route Quality Evaluation

- [ ] Create seed locations using public places rather than private addresses.
- [ ] Add evaluation script or admin command.
- [ ] Save evaluation output as JSON.
- [ ] Save route geometries as GeoJSON.
- [ ] Review seed outputs manually on map.
- [ ] Record bad route examples and reason labels.
- [ ] Tune scoring weights.
- [ ] Tune OSM tag filters.
- [ ] Tune deduplication thresholds.
- [ ] Decide MVP readiness for loops.

## 18. Testing And Verification

- [ ] Backend unit tests pass.
- [ ] Backend API tests pass.
- [ ] Frontend component tests pass.
- [ ] Frontend build passes.
- [ ] Docker build passes.
- [ ] Local production container starts.
- [ ] `/healthz` passes in container.
- [ ] Frontend root route loads in container.
- [ ] Fixture route search succeeds in container.
- [ ] Browser smoke test passes desktop viewport.
- [ ] Browser smoke test passes mobile viewport.

## 19. Railway Deployment

- [ ] Create Railway project.
- [ ] Connect repository.
- [ ] Configure Dockerfile deployment.
- [ ] Set Railway variables:
  - [ ] `APP_ENV=production`
  - [ ] `PORT`
  - [ ] geocoding provider key
  - [ ] map tile public config if needed
  - [ ] CORS/allowed host values
  - [ ] route cap settings
  - [ ] scoring weights if configured by env
- [ ] Configure health check path `/healthz`.
- [ ] Deploy service.
- [ ] Verify public URL.
- [ ] Run smoke search from a public seed location.
- [ ] Check Railway logs for errors and redaction.
- [ ] Add custom domain if desired.
- [ ] Document rollback process.

## 20. MVP Launch Gate

- [ ] User can enter an address or place name.
- [ ] App returns 5-10 plausible routes for at least 5 seed urban/suburban locations.
- [ ] One-way and out-and-back routes show correct distances.
- [ ] Results explain why routes were recommended.
- [ ] Map inspection works.
- [ ] Empty states help users relax filters.
- [ ] Route search returns within 10 seconds for typical seed locations.
- [ ] Production logs avoid precise addresses.
- [ ] Railway deployment can be recreated from README.
