FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir ".[web]" && useradd --create-home app
USER app
ENV PORT=8000 HARNESS_ALLOW_UPLOADS=0
EXPOSE 8000
CMD ["sh","-c","exec gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 2 --timeout 30 --access-logfile - harness_chat.portal:application"]
