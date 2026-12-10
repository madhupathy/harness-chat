FROM python:3.13-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir "harness-profiler @ git+https://github.com/madhupathy/harness-profiler.git@6ee926f1d672ff3d530fbc3596be94601e4555c2" "gunicorn==23.0.0"
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir --no-deps . && useradd --create-home app
USER app
ENV PORT=8000 HARNESS_ALLOW_UPLOADS=0
EXPOSE 8000
CMD ["sh","-c","exec gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 2 --timeout 30 --access-logfile - harness_chat.portal:application"]
