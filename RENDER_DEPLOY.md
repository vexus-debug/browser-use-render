# Self-hosted Browser Use on Render

This service runs the open-source Browser Use agent and a locally installed Chromium browser inside its own Docker container. It does **not** use Browser Use Cloud or require a Browser Use API key.

## Deploy

Create a Docker Web Service from this repository, using `render.Dockerfile`.

## Environment variables

Required:
- `API_AUTH_TOKEN`: bearer token protecting this API. Render can generate it.
- One model provider key, depending on `LLM_PROVIDER`.

Model configuration:
- `LLM_PROVIDER`: `openai` (default), `google`, or `anthropic`.
- `LLM_MODEL`: defaults to `gpt-4.1`; choose a model supported by the selected provider.
- `OPENAI_API_KEY`: required for OpenAI.
- `GOOGLE_API_KEY` or `GEMINI_API_KEY`: required for Google Gemini.
- `ANTHROPIC_API_KEY`: required for Anthropic.

The LLM provider is separate from Browser Use hosting. Browser Use and Chromium run inside this Render service; the model provider charges according to its own API pricing.

## API

- `GET /health`: health check.
- `POST /tasks`: run a browser task with `Authorization: Bearer YOUR_API_AUTH_TOKEN`.

Example:

```bash
curl -X POST https://YOUR-RENDER-SERVICE.onrender.com/tasks \
  -H "Authorization: Bearer YOUR_API_AUTH_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"task":"Open example.com and report the page title"}'
```

## Limitations

Render's free web services sleep when idle and have limited memory, request duration, and ephemeral local storage. This starter API executes a task synchronously and is intended for small tasks, not persistent browser profiles or high concurrency.
