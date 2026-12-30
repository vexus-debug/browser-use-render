FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir \
    browser-use==1.0.12 \
    fastapi==0.115.6 \
    "uvicorn[standard]==0.34.0" \
    && playwright install --with-deps chromium

COPY render_api.py /app/render_api.py

EXPOSE 10000

CMD ["sh", "-c", "uvicorn render_api:app --host 0.0.0.0 --port ${PORT:-10000}"]
