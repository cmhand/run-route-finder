# Running Route Finder

Running Route Finder is a Railway-ready web app that helps runners discover nearby route options from an address or place name. It implements the PRD in this folder as a self-contained MVP: address search, configurable route preferences, ranked route results, route explanations, detail panels, and an interactive map view.

The first implementation runs without paid APIs by using a deterministic demo geocoder and generated runnable network. It also includes optional Nominatim geocoding and Overpass/OpenStreetMap network loading for real map data when those providers are enabled in the environment.

## Run Locally

```bash
python3 -m backend.app
```

Then open `http://localhost:8000`.

Useful checks:

```bash
python3 -m unittest discover backend/tests
python3 -m backend.app
```

## Railway Deploy

1. Create a Railway project.
2. Connect this repository.
3. Railway will use the Dockerfile.
4. Set variables from `.env.example` as needed.
5. Keep the health check path as `/healthz`.

The service binds to `$PORT` automatically.

## Production Variables

- `APP_ENV=production`
- `APP_VERSION`
- `PORT`
- `ALLOWED_ORIGINS`
- `GEOCODING_PROVIDER`
- `NOMINATIM_USER_AGENT`
- `NETWORK_PROVIDER`
- `OVERPASS_URL`
- route defaults and safety caps from `.env.example`
- scoring weights from `.env.example`

For a real geocoding provider, add the provider key variable in the corresponding backend provider implementation.

To try live OSM-backed searches in an environment with outbound network access:

```bash
GEOCODING_PROVIDER=nominatim NETWORK_PROVIDER=overpass python3 -m backend.app
```

## API

### `POST /api/routes/search`

```json
{
  "addressText": "Freedom Park, Charlotte, NC",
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

The response includes the resolved query, ranked routes, GeoJSON geometry, score breakdown, explanations, and warnings.

## Current MVP Notes

- The app does not store searched addresses.
- Production logs redact raw address text and round coordinates.
- The default demo route engine is useful for development and product validation. Set `NETWORK_PROVIDER=overpass` to use live OSM way data.
- Loop generation is included with conservative caps and can be treated as beta until route QA confirms enough quality.
