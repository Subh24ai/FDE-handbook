# ---- build stage: install dependencies into a virtualenv ----
FROM python:3.14-slim AS build
WORKDIR /opt
RUN python -m venv /opt/venv
COPY requirements.txt .
RUN /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# ---- runtime stage: only the venv and the app, running as non-root ----
FROM python:3.14-slim
RUN useradd --create-home --uid 10001 appuser
COPY --from=build /opt/venv /opt/venv
WORKDIR /app
COPY app/ ./app/
USER appuser
ENV PATH="/opt/venv/bin:$PATH" PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
