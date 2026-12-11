# syntax=docker/dockerfile:1

FROM ghcr.io/lavalink-devs/lavalink:4@sha256:87ae53e60dc147c9dddb28e126ce503a26bc8d1477ed8d99543614677882afff AS lavalink

FROM node:22-bookworm-slim@sha256:d649c27dae7ba0137b3cef5dd75baa422c08dc3d9e3fc0c23dfb172dc3cc6436 AS yt-cipher

ARG YT_CIPHER_COMMIT=19779dd9232584c9929da40b985feb84c2348930

WORKDIR /build

ADD --checksum=sha256:b8973e1fc3c6410490fc04d1d9cd653636d17e137830f0c118f5c8a10420f4b1 \
    https://github.com/Sagexdd/yt-cipher/archive/${YT_CIPHER_COMMIT}.tar.gz \
    /tmp/yt-cipher.tar.gz

COPY docker/cipher/ /tmp/cipher-fix/

RUN tar --extract --gzip --file=/tmp/yt-cipher.tar.gz --strip-components=1 \
    && cp /tmp/cipher-fix/solvers.ts src/ejs/yt/solver/solvers.ts \
    && cp /tmp/cipher-fix/nsig.ts /tmp/cipher-fix/setup.ts src/ejs/yt/solver/ \
    && cp /tmp/cipher-fix/utils.ts src/ejs/utils.ts \
    && cp /tmp/cipher-fix/player.ts src/player.ts \
    && cp /tmp/cipher-fix/test-solvers.mjs test-solvers.mjs \
    && cp /tmp/cipher-fix/test-player.mjs test-player.mjs \
    && npm pkg set overrides.body-parser=1.20.9 overrides.proxy-addr=2.0.8 overrides.qs=6.17.1 \
    && npm pkg set dependencies.meriyah=7.4.2 \
    && npm install --package-lock-only \
    && npm ci \
    && npm run build \
    && node test-solvers.mjs \
    && node test-player.mjs \
    && npm prune --omit=dev \
    && npm audit --omit=dev

FROM python:3.12-slim-bookworm@sha256:a116514e19457bcb7af7efe9c3dd0b9b71e85b317694e7882a1c52aa15a78134

ARG YOUTUBE_PLUGIN_VERSION=f45bbb7aebfcbc1c553769e04af6cd43afa8b7c3

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    JAVA_OPTS="-Xms128M -Xmx512M" \
    LAVALINK_HOST=127.0.0.1 \
    LAVALINK_PORT=2333 \
    LAVALINK_PASSWORD=youshallnotpass \
    LAVALINK_SECURED=false \
    XDG_CACHE_HOME=/app/data/yt-cipher-cache

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 --shell /usr/sbin/nologin flash105 \
    && mkdir -p /app/data/yt-cipher-cache /opt/Lavalink/plugins /opt/yt-cipher \
    && chown -R flash105:flash105 /app /opt/Lavalink /opt/yt-cipher

WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && python -m pip check \
    && python -m pip uninstall --yes pip setuptools

COPY --from=lavalink --chown=flash105:flash105 /opt/Lavalink/Lavalink.jar /opt/Lavalink/Lavalink.jar
COPY --from=yt-cipher /usr/local/bin/node /usr/local/bin/node
COPY --from=yt-cipher /usr/local/LICENSE /usr/share/licenses/flash105/node-LICENSE
COPY --from=yt-cipher --chown=flash105:flash105 /build/dist /opt/yt-cipher/dist
COPY --from=yt-cipher --chown=flash105:flash105 /build/node_modules /opt/yt-cipher/node_modules
COPY --from=yt-cipher --chown=flash105:flash105 /build/package.json /opt/yt-cipher/package.json
COPY --from=yt-cipher --chown=flash105:flash105 /build/public /opt/yt-cipher/dist/public
COPY --from=yt-cipher --chown=flash105:flash105 /build/LICENSE /usr/share/licenses/flash105/yt-cipher-LICENSE

ADD --checksum=sha256:b0525dbc04d7d6204877dff299bc3cf087aaf5a2909c2186b18b7bf0662789c5 \
    --chown=flash105:flash105 \
    https://maven.lavalink.dev/snapshots/dev/lavalink/youtube/youtube-plugin/${YOUTUBE_PLUGIN_VERSION}/youtube-plugin-${YOUTUBE_PLUGIN_VERSION}.jar \
    /opt/Lavalink/plugins/youtube-plugin.jar

ADD --checksum=sha256:bdc661a91a465e3266e9031cffc6698e9c0c22c8e33e771e26d682353c2d3a1b \
    https://raw.githubusercontent.com/lavalink-devs/Lavalink/e8503fd/LICENSE \
    /usr/share/licenses/flash105/lavalink-LICENSE

ADD --checksum=sha256:ffa7f85dfe3dd5da7eb6e5609ea4d7c9b8b4e43d62f0a02ebe86bc282a9498fc \
    https://raw.githubusercontent.com/lavalink-devs/youtube-source/${YOUTUBE_PLUGIN_VERSION}/LICENSE \
    /usr/share/licenses/flash105/youtube-source-LICENSE

COPY --chown=flash105:flash105 main.py .
COPY --chown=flash105:flash105 musicbot ./musicbot
COPY --chown=flash105:flash105 application.yml /opt/Lavalink/application.yml
COPY --chown=flash105:flash105 docker/entrypoint.py /app/entrypoint.py
COPY --chown=flash105:flash105 docker/healthcheck.py /app/healthcheck.py
COPY LICENSE /usr/share/licenses/flash105/flash105-LICENSE
COPY THIRD_PARTY_NOTICES.md /usr/share/licenses/flash105/THIRD_PARTY_NOTICES.md
COPY docker/cipher/LICENSE /usr/share/licenses/flash105/yt-dlp-ejs-LICENSE

VOLUME ["/app/data"]

USER flash105

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "/app/healthcheck.py"]

CMD ["python", "/app/entrypoint.py"]
