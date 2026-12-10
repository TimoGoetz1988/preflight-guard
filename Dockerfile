FROM python:3.12-slim-bookworm AS builder
WORKDIR /app
COPY pyproject.toml README.md ./
COPY guard_core ./guard_core
COPY api ./api
COPY policies ./policies
RUN pip install --no-cache-dir .

FROM python:3.12-slim-bookworm
RUN useradd -u 10001 -m appuser
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY guard_core ./guard_core
COPY api ./api
COPY policies ./policies
ENV GUARD_POLICY_DIR=/app/policies
USER appuser
EXPOSE 8080
CMD ["uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8080"]