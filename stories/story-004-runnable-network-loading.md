# STORY-004: Nearby Runnable Network Loading

## User Story

As a runner, I want the app to inspect nearby runnable streets and paths so that generated routes come from actual map data.

## Acceptance Criteria

- Backend loads a graph around the resolved coordinate and search radius.
- Graph includes residential streets, service roads when accessible, footways, paths, trails, cycleways when pedestrian-accessible, park paths, and greenways.
- Graph excludes or heavily penalizes motorways, restricted-access paths, private roads, and unsafe major-road segments.
- Network loading has hard timeouts, radius limits, and node/edge count limits.
- Graph loading failures return a distinct error from "no routes found."
- Loaded graph metadata tracks source, timestamp, radius, node count, edge count, and warnings.

## Implementation Notes

- Use OSMnx for MVP extraction and conversion to a NetworkX graph.
- Build OSM tag filters in a dedicated module with tests.
- Cache loaded networks by rounded coordinate and radius to avoid repeated Overpass calls.
- Consider filesystem cache first; add Redis only after MVP if Railway instance restarts become painful.
- Return partial warnings when optional metadata is missing.

## Dependencies

- STORY-002.
- STORY-003.

## Test Notes

- Unit test OSM tag inclusion/exclusion.
- Use small fixture graphs for route engine tests.
- Keep live OSM extraction tests opt-in because network data changes and external calls can be slow.

## Railway Notes

- Docker image must include any system packages required by geospatial Python dependencies.
- Configure graph cache directory to a writable path.
- Keep maximum radius conservative for Railway CPU and memory limits.
