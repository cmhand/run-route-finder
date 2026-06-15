# STORY-003: Address Geocoding Service

## User Story

As a runner, I want to enter an address or place name so that the app can find routes near the resolved location.

## Acceptance Criteria

- Backend accepts `addressText` and resolves it to latitude, longitude, display label, and provider confidence when available.
- Invalid or ambiguous locations produce actionable errors.
- Geocoding responses are cached by normalized address text.
- Search requests never require the browser to call the geocoding provider directly.
- API response includes the resolved query location.
- Tests cover successful geocode, not found, provider failure, timeout, and ambiguous result.

## Implementation Notes

- Start with a provider abstraction:
  - `Geocoder.geocode(address_text) -> GeocodeResult`
  - Nominatim, LocationIQ, Mapbox, or Google can be plugged in later.
- For MVP, prefer a provider with clear production terms and API keys. Nominatim is good for prototypes but has usage policy constraints.
- Normalize address input for cache keys but preserve original text in responses.
- Keep timeout short and return a clear `GEOCODING_UNAVAILABLE` error if the provider fails.

## Dependencies

- STORY-001.
- STORY-002.

## Test Notes

- Use mocked provider responses.
- Add one integration test behind an opt-in environment flag for real provider validation.

## Railway Notes

- Store geocoding API keys as Railway variables.
- Configure provider timeout and cache TTL through environment variables.
