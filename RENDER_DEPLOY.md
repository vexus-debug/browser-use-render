# Browser Use on Render

This fork adds a small authenticated HTTP API around the upstream Browser Use Python library.

## Deploy on Render

Create a Docker Web Service from this repository, using `render.Dockerfile` as the Dockerfile path.

Required environment variables:

- `API_AUTH_TOKEN`: a long random bearer token (Render can generate this).
- `BROWSER_USE_API_KEY`: an API key from Browser Use Cloud. Browser Use's default agent configuration uses its hosted model/browser gateway.

The free Render instance may sleep when idle and is not intended for persistent browser sessions. Browser execution and model usage through Browser Use Cloud are separately subject to Browser Use pricing.

## API

- `GET /health`: health check.
- `POST /tasks`: submit a task with `Authorization: Bearer YOUR_API_AUTH_TOKEN`.

Example:

```bash
curl -X POST https://YOUR-RENDER-SERVICE.onrender.com/tasks \
  -H "Authorization: Bearer YOUR_API_AUTH_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"task":"Open example.com and report the page title"}'
```

The upstream Browser Use project remains MIT-licensed. This deployment wrapper does not change the upstream license.
