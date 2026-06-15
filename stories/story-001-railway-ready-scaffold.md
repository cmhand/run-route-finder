# STORY-001: Railway-Ready Application Scaffold

## User Story

As a developer, I want a production-shaped project scaffold so that the Running Route Finder can be built, tested, and deployed to Railway without rework.

## Acceptance Criteria

- Repository contains a `backend/` FastAPI app and a `frontend/` React + Vite app.
- Production build serves frontend static files from the FastAPI service.
- Local development supports separate frontend and backend dev servers.
- Dockerfile builds frontend assets, installs backend dependencies, and starts the API.
- Railway can deploy the app as one web service using the Dockerfile.
- Health check endpoint returns app version, environment name, and dependency readiness.
- README explains local setup, required environment variables, and Railway deployment steps.

## Implementation Notes

- Prefer Python 3.12 for backend and Node LTS for frontend build.
- Use `uvicorn` or `gunicorn` with Uvicorn workers for production.
- Keep the first deploy database-free.
- Add `/healthz` and `/api/version`.
- Use Docker because OSMnx, GeoPandas, Shapely, and related geospatial dependencies can be fragile under generic buildpacks.

## Dependencies

- None.

## Test Notes

- Verify Docker image builds locally.
- Verify `/healthz` returns `200`.
- Verify production container can serve the frontend root route and `/api/version`.

## Railway Notes

- Railway service should expose the port from `$PORT`.
- Container command should bind `0.0.0.0:$PORT`.
- Add a Railway health check path of `/healthz`.
