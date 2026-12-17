FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /uvx /bin/

WORKDIR /app

ENV \
    # Skip development dependencies.
    UV_NO_DEV=1 \
    # Precompile the `.py` files for faster startup.
    UV_COMPILE_BYTECODE=1 \
    # Silence the warning caused by the cached mount being on a different filesystem.
    UV_LINK_MODE=copy \
    # [Optional]: use the image's Python and never download one.
    UV_PYTHON_DOWNLOADS=0

# 1st `RUN`: dependencies only
RUN \
    # Keep uv's cache between builds, outside the images.
    --mount=type=cache,target=/root/.cache/uv \
    # Make the lock file visible for this step only, without copying it into a layer.
    --mount=type=bind,source=uv.lock,target=uv.lock \
    # Also mount `pyproject.toml`: uv can sync from `uv.lock` alone, but only as an experimental feature.
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    # `--frozen` doesn't re-lock or check whether the lock is still in sync with `pyproject.toml`.
    # `--no-install-project` installs dependencies only. The code hasn't been copied in yet, so there's nothing else to install.
    uv sync --frozen --no-install-project

COPY . .

RUN --mount=type=cache,target=/root/.cache/uv \
    # `--locked` checks the lock (i.e. resolves) against `pyproject.tomlp`:
    # - It installs the project (`--no-install-project` is gone), which is quick because dependencies are already there.
    # - It fails, should `uv.lock` doesn't match `pyproject.toml`.
    uv sync --locked

# Put the environment's fastapi first on the PATH.
ENV PATH="/app/.venv/bin:$PATH"

# [Optional]: document which port the app listens on.
EXPOSE 8000

CMD ["fastapi", "run", "api/main.py", "--port", "8000"]