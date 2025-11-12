#!/bin/sh
set -e

# Always ensure dependencies are installed inside the mounted workspace.
uv sync --frozen --no-dev

exec "$@"
