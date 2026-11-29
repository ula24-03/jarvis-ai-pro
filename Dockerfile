FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/* && useradd -m -u 10001 jarvis
WORKDIR /app
COPY --chown=jarvis:jarvis main.py ./
COPY --chown=jarvis:jarvis jarvis ./jarvis
RUN mkdir -p /app/memory /app/models /app/logs && chown -R jarvis:jarvis /app/memory /app/models /app/logs
USER jarvis
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
VOLUME ["/app/memory"]
CMD ["python", "main.py"]
