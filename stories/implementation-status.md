# Implementation Status

Generated from the story backlog after the first working MVP build.

## Done

- Railway-friendly single-service scaffold.
- Standard-library Python web server that serves both API and frontend.
- Health, version, and config endpoints.
- Route search API at `POST /api/routes/search`.
- Typed configuration, route request parsing, response shaping, and structured errors.
- Demo geocoding provider with deterministic coordinates.
- Optional Nominatim geocoding provider.
- Demo runnable-network provider with greenway, park path, residential, and major-road attributes.
- Optional Overpass/OpenStreetMap network provider behind `NETWORK_PROVIDER=overpass`.
- Bounded no-cutback one-way route generation.
- Out-and-back route generation.
- Conservative loop candidate generation.
- Hard filters, weighted scoring, score breakdown, and route explanations.
- Privacy-conscious structured logs with redacted location behavior.
- Browser UI with address input, preference controls, route cards, route detail panel, warnings, empty/error states, and SVG map inspection.
- Responsive desktop and mobile layout checks.
- Unit tests for config, geocoding, search orchestration, and scoring.
- Railway `Dockerfile`, `railway.json`, `.env.example`, and deployment README.

## Verification Completed

- `python3 -m unittest discover backend/tests`: passing.
- Local health endpoint on port `8001`: passing.
- Local route search API on port `8000`: passing before restart.
- Browser check on `http://127.0.0.1:8001`: 10 route cards, 10 map paths, one selected card, populated route detail, warning displayed, no horizontal overflow.
- Browser console warning/error check on first server pass: clean.

## Not Verified Locally

- Docker build: Docker is not installed in this environment.
- Live Nominatim and Overpass calls: local network is restricted; providers are implemented but should be verified from Railway or another environment with outbound access.

## Recommended Next Hardening

- Deploy to Railway with default demo providers and verify `/healthz`.
- Add production variables for `GEOCODING_PROVIDER=nominatim` and `NETWORK_PROVIDER=overpass` only after provider usage policies are accepted.
- Run seed-location route quality QA using public places.
- Tune Overpass radius, graph caps, and scoring weights from real route examples.
