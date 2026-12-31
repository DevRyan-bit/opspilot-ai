FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN useradd --create-home --uid 10002 appuser

COPY requirements.txt ./
# pip is not needed at runtime, and its bundled libraries show up in vulnerability scans.
RUN pip install --no-cache-dir -r requirements.txt && pip uninstall -y pip

COPY app ./app

USER 10002
EXPOSE 8100
HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8100/health')"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8100"]
