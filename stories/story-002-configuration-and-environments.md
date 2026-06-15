# STORY-002: Configuration, Secrets, And Environment Model

## User Story

As an operator, I want centralized configuration so that route search behavior, API keys, cache settings, and deployment settings can be changed safely without code edits.

## Acceptance Criteria

- Backend reads config from environment variables with typed validation.
- Frontend reads only public config values at build time.
- Missing required secrets fail startup with clear errors.
- Route defaults are configurable:
  - search radius
  - minimum one-way distance
  - maximum total distance
  - result limit
  - route scoring weights
  - graph search caps
- Local `.env.example` documents every variable.
- Railway-specific variables are documented separately in README.
- No precise address, API key, or raw coordinate is printed in normal logs.

## Implementation Notes

- Use Pydantic settings in the backend.
- Provide defaults that allow local development with mock or free geocoding.
- Treat scoring weights as structured config so the formula can be tuned without redeploying code later.
- Keep frontend env values prefixed with `VITE_`.

## Dependencies

- STORY-001.

## Test Notes

- Unit test required and optional config parsing.
- Test invalid scoring weights and invalid distance bounds.
- Test that sensitive config fields are redacted in log output.

## Railway Notes

- Document `PORT`, `APP_ENV`, geocoding provider keys, cache controls, and CORS origins.
- Keep production CORS restricted to the Railway app domain or custom domain.
