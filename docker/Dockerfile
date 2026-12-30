# The sandbox image: slim Python with pytest, a normal (non-root) user, nothing secret.
# Build it with:  docker build -t preflight-sandbox docker
FROM python:3.11-slim
RUN pip install --no-cache-dir pytest==9.0.3 \
 && useradd --create-home --uid 1000 agent \
 && install -d -o agent -g agent /work
USER agent
WORKDIR /work
