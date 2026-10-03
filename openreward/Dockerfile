# Multi-stage Dockerfile for Thaw OpenReward environment.
# Stage 1: Build the thaw-sim Rust binary.
# Stage 2: Python runtime with the OR server and compiled binary.

# -- Stage 1: Rust build --
FROM rust:1.99-bookworm AS builder

RUN apt-get update && apt-get install -y cmake && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY Cargo.toml Cargo.lock ./
COPY thaw-sim/ thaw-sim/
COPY thaw-protocol/ thaw-protocol/
# thaw-bridge is a workspace member; cargo needs its manifest even though
# only thaw-sim is built.
COPY thaw-bridge/ thaw-bridge/

RUN cargo build --release --bin thaw-sim

# -- Stage 2: Python runtime --
FROM python:3.12-slim-bookworm

WORKDIR /app

# Copy the compiled binary
COPY --from=builder /build/target/release/thaw-sim /usr/local/bin/thaw-sim

# Copy episode configs and rules JSON (read by the sim at runtime)
COPY episodes/ /app/episodes/
COPY thaw-rules.json /app/thaw-rules.json

# Install Python dependencies (includes the openreward SDK)
COPY openreward/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy our server code as thaw_or package to avoid shadowing the
# installed openreward SDK. The server.py imports from openreward.environments
# (the SDK) and from .sim_manager etc. (relative imports within thaw_or).
COPY openreward/ /app/thaw_or/

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1

CMD ["python", "-m", "thaw_or.server"]
