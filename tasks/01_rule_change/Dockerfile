# Sandbox image for this task: everything the billing app needs to run offline, plus pytest and freezegun.
# The app's code is not inside; it is mounted at /work for each run. Build it from the project folder with:
#   docker build -t preflight-billing -f tasks/01_rule_change/Dockerfile tasks/01_rule_change/repo/backend
FROM python:3.11-slim
# The same system packages as in the app's own Dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
      postgresql-client libpango-1.0-0 libpangocairo-1.0-0 libpangoft2-1.0-0 libgdk-pixbuf-2.0-0 libffi-dev \
 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt pytest==9.0.3 freezegun==1.5.5 \
 && useradd --create-home --uid 1000 agent \
 && install -d -o agent -g agent /work
# The app does not start without these two. Both are harmless: a database in memory and a made-up word.
ENV DATABASE_URL=sqlite:// SECRET_KEY=dummy
USER agent
WORKDIR /work
