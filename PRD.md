# Running Route Finder PRD

## 1. Product Summary

Running Route Finder is an application that helps runners discover nearby running routes from an address, with route recommendations based on a configurable definition of what makes a route "good."

The initial product focuses on neighborhood running routes where a user can run at least a specified distance in one direction without needing to cut back, repeat the same street segment, or manually piece together a route. The app should also support filters for greenways, trails, parks, loops, out-and-back routes, distance, elevation, and road/path characteristics.

## 2. Problem Statement

Runners often want to know where they can run from a specific location, but generic map and routing tools are optimized for point-to-point navigation. They do not answer questions like:

- Where nearby can I run at least one mile one way without doubling back?
- Are there local greenways, trails, parks, or low-traffic neighborhood routes?
- Which nearby routes are loops, out-and-backs, or long uninterrupted segments?
- How long is the one-way route, the return route, or the full loop?
- Which option is best according to my personal route preferences?

Users currently solve this manually by inspecting maps, trying routes, asking local runners, or using apps that rely heavily on existing user-uploaded routes. This product should generate and rank candidate routes algorithmically from map data.

## 3. Target Users

### Primary User

Recreational runners who want to find nearby runnable routes from a home, hotel, workplace, school, or travel destination.

### Secondary Users

- Runners traveling to unfamiliar neighborhoods.
- Beginners looking for simple, safe, predictable routes.
- Marathon or half-marathon trainees looking for configurable distances.
- Running clubs scouting routes near meeting locations.
- Walkers or joggers who want similar path discovery with lighter constraints.

## 4. Goals

- Let a user enter an address and find nearby running routes.
- Let a user define what a "good route" means through filters and preferences.
- Generate candidate routes from map/path data, not only from pre-existing uploaded routes.
- Show clear route distance information:
  - one-way distance
  - there-and-back distance
  - loop distance, when applicable
- Let the user click a route and inspect it on a map.
- Make route recommendations explainable: users should understand why each route was suggested.

## 5. Non-Goals For MVP

- Full social fitness network.
- User-uploaded activity tracking.
- Turn-by-turn voice navigation.
- Mobile-native app.
- Real-time safety, lighting, crime, or traffic prediction.
- Guaranteed sidewalk availability where map data is incomplete.
- Personalized recommendations based on historical run data.
- Integration with Garmin, Strava, Apple Health, or wearable devices.

These may become future features.

## 6. Core User Stories

### Address-Based Discovery

As a runner, I want to enter an address so that I can find running routes near that location.

Acceptance criteria:

- User can enter an address or place name.
- App geocodes the location to a map coordinate.
- App searches for routes within a configurable radius around the location.
- App displays route recommendations near that location.

### Configurable Route Quality

As a runner, I want to define what makes a good route so that the app recommends routes that match my preferences.

Acceptance criteria:

- User can set minimum one-way distance.
- User can select preferred route type:
  - one-way segment
  - out-and-back
  - loop
  - any
- User can prefer or require greenways/trails.
- User can avoid or penalize major roads.
- User can prefer lower elevation gain.
- User can see why a route scored well or poorly.

### One-Way No-Cutback Route Search

As a runner, I want to find a route where I can run more than one mile one way without cutting back on myself.

Acceptance criteria:

- App generates routes that do not repeat the same segment in the outbound path.
- App avoids immediate reversals unless the selected route type is out-and-back after the endpoint.
- App reports outbound distance separately from total route distance.
- App filters out routes that fail the user's minimum one-way distance.

### Greenway And Trail Filtering

As a runner, I want to find routes using greenways or trails so that I can run away from traffic.

Acceptance criteria:

- User can filter for routes that contain a minimum percentage of trail, path, park, or greenway segments.
- Route card displays estimated greenway/trail percentage.
- Map highlights greenway/trail portions when possible.

### Route Results

As a runner, I want a ranked list of routes so that I can compare options quickly.

Acceptance criteria:

- Results display route name or generated label.
- Results display route type.
- Results display one-way distance.
- Results display total distance.
- Results display score or quality indicators.
- Results display relevant attributes such as greenway percentage, road avoidance, elevation, and crossings when available.

### Map Inspection

As a runner, I want to click a route and see it on a map so that I can inspect the route before running it.

Acceptance criteria:

- Clicking a route opens or focuses a map view.
- Selected route is visually distinct.
- Start and endpoint are visible.
- Loop routes show the full loop.
- Out-and-back routes distinguish outbound and return if useful.
- Route details remain visible alongside or below the map.

## 7. MVP Scope

### Included

- Web application.
- Address search.
- Map display.
- Nearby pedestrian/path network lookup.
- Candidate route generation.
- Route scoring.
- Route list.
- Route detail view.
- Configurable filters:
  - minimum one-way distance
  - route type
  - search radius
  - greenway/trail preference
  - avoid major roads
  - elevation preference, if elevation data is available

### Excluded

- User accounts.
- Saving favorite routes.
- Activity recording.
- Live GPS navigation.
- Social sharing.
- Paid route marketplace.
- Native iOS or Android application.

## 8. Route Types

### One-Way Segment

A route from a start point to an endpoint with no repeated street/path segments.

Use case:

- "Show me where I can run at least one mile in one direction."

Displayed distance:

- One-way distance.

### Out-And-Back

A one-way segment that the runner returns along in reverse.

Use case:

- "Show me a 2-4 mile route where the outbound section is at least one mile."

Displayed distance:

- One-way distance.
- There-and-back distance.

### Loop

A closed route that starts and ends near the same point without simply retracing the same path.

Use case:

- "Show me a 3 mile loop from this address."

Displayed distance:

- Loop distance.

### Hybrid

A route that combines a one-way segment, partial loop, or connector.

Use case:

- Future enhancement for more advanced routing.

MVP handling:

- Avoid unless naturally generated by the loop algorithm.

## 9. Route Quality Model

The app should treat "good route" as a configurable scoring model. Filters remove unacceptable routes; scoring ranks acceptable routes.

### Hard Filters

Hard filters exclude routes from results.

Examples:

- Minimum one-way distance: 1.0 mile.
- Maximum total distance: 6.0 miles.
- Route type must be loop.
- Must include at least 50% greenway/trail.
- Must start within 0.25 miles of the entered address.

### Soft Preferences

Soft preferences influence ranking.

Examples:

- Prefer greenways and trails.
- Prefer lower traffic road classes.
- Prefer fewer crossings.
- Prefer lower elevation gain.
- Prefer routes with fewer turns.
- Prefer routes closer to the address.
- Prefer routes with longer uninterrupted segments.

### Initial Scoring Formula

Each candidate route receives a score from 0 to 100.

Suggested MVP weights:

- Distance fit: 25%
- No-cutback quality: 20%
- Greenway/trail/path percentage: 20%
- Road safety proxy: 15%
- Route simplicity: 10%
- Elevation fit: 5%
- Start proximity: 5%

The exact formula should be tunable and logged for debugging.

### Score Explanation

Each route should include short scoring reasons.

Examples:

- "1.4 mi outbound without repeated segments."
- "72% greenway/path."
- "Avoids primary and trunk roads."
- "Low elevation gain."
- "Starts 0.2 mi from address."

## 10. Route Generation Requirements

### Nearby Network

The app needs a graph of nearby runnable segments.

Segment types should include:

- residential streets
- service roads, when pedestrian-accessible
- footways
- paths
- trails
- cycleways, when pedestrian-accessible
- park paths
- greenways

Segment types should penalize or avoid:

- motorways
- trunk roads
- primary roads without pedestrian infrastructure
- private roads
- restricted-access paths

### Candidate Generation

The route engine should:

- Snap the address coordinate to nearby runnable network nodes.
- Search from one or more nearby start nodes.
- Generate simple paths that do not repeat edges.
- Stop expanding once candidate distance limits are reached.
- Generate route candidates for each selected route type.
- Deduplicate visually similar routes.
- Return the highest-scoring candidates.

### No-Cutback Detection

For the MVP, a route should be considered "cutting back" if:

- It repeats the same graph edge before the return leg.
- It reverses direction along the same edge before reaching the endpoint.
- It creates a short spur and immediately returns.

Advanced future detection:

- Penalize sharp heading reversals.
- Penalize paths that are geographically close to previously traversed segments in the opposite direction.
- Detect "lollipop" shapes separately from pure out-and-back routes.

### Loop Detection

Loop candidates should:

- Start and end near the same start node.
- Avoid repeating edges.
- Meet minimum and maximum distance constraints.
- Avoid tiny loops that only circle a block unless the user asks for short routes.
- Prefer loops with sensible shape and limited overlap.

## 11. Data Sources

### Required

- Geocoding service for address to coordinate.
- OpenStreetMap-derived pedestrian/path/street network.
- Base map tiles for display.

### Optional

- Elevation data.
- Park/greenway polygon data.
- Sidewalk data, where available.
- Road speed or road class metadata.
- Crosswalk/intersection metadata.

### Candidate Technical Sources

- OpenStreetMap for streets, paths, parks, trails, and greenways.
- OSMnx for prototyping graph extraction and analysis.
- NetworkX for graph traversal and candidate route generation.
- Leaflet or MapLibre for web map display.
- OpenRouteService, GraphHopper, OSRM, or Valhalla for production routing alternatives.

## 12. User Experience

### Primary Screen

The primary screen should be the route finder, not a marketing page.

Core elements:

- Address input.
- Route preference controls.
- Results list.
- Interactive map.

### Search Controls

Recommended MVP controls:

- Address input.
- Search radius:
  - 0.5 mi
  - 1 mi
  - 2 mi
  - 5 mi
- Minimum one-way distance.
- Target total distance.
- Route type segmented control:
  - Any
  - One-way
  - Out-and-back
  - Loop
- Greenway/trail preference:
  - Off
  - Prefer
  - Require
- Avoid major roads toggle.
- Elevation preference:
  - Any
  - Flatter
  - Hills ok

### Results List

Each result should show:

- Generated route name.
- Route type.
- One-way distance.
- Total distance.
- Route score.
- Key attributes:
  - greenway/trail percentage
  - elevation gain
  - major-road exposure
  - estimated crossings
- Short explanation of why it matched.

### Route Detail

Route detail should show:

- Full map geometry.
- Distance summary.
- Surface/path composition if available.
- Elevation summary if available.
- Route score breakdown.
- Warnings or data limitations.

### Empty State

If no routes match:

- Explain which filters may be too restrictive.
- Offer one-click relaxations:
  - reduce minimum distance
  - expand search radius
  - switch greenway from require to prefer
  - allow out-and-back routes

## 13. Functional Requirements

### FR1: Address Search

The system must allow a user to enter an address or place name and resolve it to a geographic coordinate.

### FR2: Network Loading

The system must load or request nearby runnable network data around the resolved coordinate.

### FR3: Candidate Route Generation

The system must generate multiple candidate routes from the nearby network.

### FR4: User-Configurable Filters

The system must allow the user to configure route preferences before generating results.

### FR5: Route Scoring

The system must score each candidate route using configurable weights.

### FR6: Route Result List

The system must display ranked route results with distances and key quality indicators.

### FR7: Map Visualization

The system must display selected route geometry on a map.

### FR8: Route Detail

The system must provide a detailed view or panel for selected routes.

### FR9: Error Handling

The system must handle invalid addresses, insufficient map data, route generation failures, and API failures.

### FR10: Data Limitations Disclosure

The system must disclose when route attributes are inferred from incomplete map data.

## 14. Non-Functional Requirements

### Performance

- MVP search should return initial results within 10 seconds for typical urban/suburban locations.
- Route generation should cap search depth and candidate count to prevent runaway graph traversal.
- The app should show progress while searching.

### Reliability

- Address lookup failures should produce clear errors.
- API failures should be distinguishable from "no route found."
- The system should degrade gracefully when elevation or greenway metadata is unavailable.

### Usability

- Route cards should be understandable without reading documentation.
- Distance units should default to miles for US users.
- Filters should be adjustable without leaving the main screen.
- Map and list should stay synchronized.

### Accessibility

- Controls should be keyboard accessible.
- Map route colors should have sufficient contrast.
- Route cards should have readable text at mobile and desktop sizes.

### Privacy

- The app should not store searched addresses in MVP unless explicitly needed.
- If analytics are used, precise address/location should not be logged without consent.

## 15. Data Model

### RouteSearchRequest

Fields:

- addressText
- latitude
- longitude
- searchRadiusMeters
- routeType
- minOneWayDistanceMeters
- targetTotalDistanceMeters
- maxTotalDistanceMeters
- greenwayPreference
- avoidMajorRoads
- elevationPreference
- resultLimit

### RouteCandidate

Fields:

- id
- name
- type
- geometry
- startCoordinate
- endCoordinate
- oneWayDistanceMeters
- totalDistanceMeters
- loopDistanceMeters
- outboundDistanceMeters
- returnDistanceMeters
- greenwayPercent
- trailPathPercent
- majorRoadPercent
- elevationGainMeters
- estimatedCrossings
- repeatedEdgeCount
- cutbackPenalty
- score
- scoreBreakdown
- warnings

### ScoreBreakdown

Fields:

- distanceFitScore
- noCutbackScore
- greenwayTrailScore
- roadSafetyProxyScore
- simplicityScore
- elevationScore
- startProximityScore
- explanation

## 16. API Design

### POST /api/routes/search

Request:

```json
{
  "addressText": "123 Main St, Charlotte, NC",
  "searchRadiusMeters": 3200,
  "routeType": "any",
  "minOneWayDistanceMeters": 1609,
  "targetTotalDistanceMeters": 5000,
  "greenwayPreference": "prefer",
  "avoidMajorRoads": true,
  "elevationPreference": "flatter",
  "resultLimit": 10
}
```

Response:

```json
{
  "query": {
    "addressText": "123 Main St, Charlotte, NC",
    "latitude": 35.2271,
    "longitude": -80.8431
  },
  "routes": [
    {
      "id": "route_001",
      "name": "Neighborhood Greenway Out-and-Back",
      "type": "out_and_back",
      "oneWayDistanceMeters": 2250,
      "totalDistanceMeters": 4500,
      "greenwayPercent": 72,
      "majorRoadPercent": 0,
      "elevationGainMeters": 24,
      "estimatedCrossings": 5,
      "score": 87,
      "explanation": [
        "1.4 mi outbound without repeated segments",
        "72% greenway/path",
        "Avoids major roads"
      ],
      "geometry": {
        "type": "LineString",
        "coordinates": []
      }
    }
  ],
  "warnings": []
}
```

## 17. Route Naming

MVP route names can be generated using available map features:

- nearby park or greenway name
- prominent street/path name
- route type
- direction or neighborhood, if available

Examples:

- "Little Sugar Creek Greenway Out-and-Back"
- "Eastover Neighborhood Loop"
- "Park Path 2.1 Mile Loop"
- "Residential One-Way Segment"

If no meaningful name is available, use a descriptive fallback.

## 18. Edge Cases

- Address cannot be geocoded.
- Address is not near a runnable network.
- Rural location has insufficient connected paths.
- Dense city has too many candidate paths.
- Map data incorrectly marks private paths as public.
- Greenway data is incomplete.
- Sidewalk data is missing.
- Route crosses roads without mapped crossings.
- Generated routes are too similar.
- Loops are technically valid but awkward or unintuitive.
- User asks for a strict route that cannot be found nearby.

## 19. MVP Success Metrics

### Product Metrics

- Percentage of searches that return at least one route.
- Median time to first route result.
- Percentage of users who click a route after searching.
- Percentage of users who adjust filters after initial search.
- Percentage of searches where users select a route.

### Quality Metrics

- Average route score selected by users.
- User feedback on route usefulness.
- False positive rate for bad routes.
- Percentage of routes with repeated outbound segments.
- Percentage of routes with major-road exposure despite avoidance enabled.

### Performance Metrics

- Geocoding latency.
- Network loading latency.
- Candidate generation latency.
- Total search latency.

## 20. Release Plan

### Phase 1: Algorithm Prototype

- Build a script or service that accepts an address.
- Download nearby runnable network data.
- Generate no-cutback one-way candidates.
- Score and return top results.
- Render route geometries for inspection.

### Phase 2: Web MVP

- Build address input and filter controls.
- Build route results list.
- Build map visualization.
- Connect UI to route search API.
- Add empty/error states.

### Phase 3: Route Quality Improvements

- Improve deduplication.
- Add loop detection.
- Add greenway/trail composition.
- Add elevation scoring.
- Tune scoring weights.

### Phase 4: User Feedback

- Add route feedback controls:
  - good route
  - bad route
  - unsafe
  - inaccurate
- Use feedback to tune scoring.

## 21. Open Questions

- Should the first version optimize for routes starting exactly at the address or routes near the address?
- Should "one-way" mean the route starts at the address, or can it start after a short walk/jog connector?
- What is the acceptable maximum search time for a high-quality result?
- Should greenways be detected strictly by OpenStreetMap tags or inferred from parks/paths?
- Should sidewalks be a hard requirement or only a scoring signal?
- Should the app support importing known race routes or public route datasets later?
- Should route results include estimated safety warnings, or would that imply more confidence than the data supports?

## 22. Recommended MVP Definition

The first useful version should support this scenario:

> A user enters an address, sets a minimum one-way distance of 1 mile, chooses "Any" or "Out-and-back," optionally prefers greenways, and receives 5-10 nearby routes ranked by how well they match. Each result shows one-way distance, total distance, route type, greenway/path percentage, and can be viewed on a map.

This version proves the core product idea: algorithmic discovery of configurable running routes from a local address.

