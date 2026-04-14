FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
RUN mkdir -p nanobot && touch nanobot/__init__.py && \
    uv pip install --system --no-cache . && \
    rm -rf nanobot

COPY nanobot/ nanobot/
RUN uv pip install --system --no-cache .

RUN useradd -m -u 1000 -s /bin/bash lvb && \
    mkdir -p /home/lvb/.low-vi-bot /home/lvb/.vi-nano-bot && \
    chown -R lvb:lvb /home/lvb /app

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN sed -i 's/\r$//' /usr/local/bin/entrypoint.sh && chmod +x /usr/local/bin/entrypoint.sh

USER lvb
ENV HOME=/home/lvb

ENTRYPOINT ["entrypoint.sh"]
CMD ["gateway"]
