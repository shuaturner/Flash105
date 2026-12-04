# Flash105

Flash105 is a self-contained Discord music bot built with `discord.py`, Lavalink v4, and the official Lavalink YouTube source plugin. The bot, Lavalink audio node, and cipher service all run inside one non-root container; no separate Lavalink install or exposed service ports are required.

## Features

- YouTube searches and direct YouTube URLs
- Slash-command playback and queue controls
- Discord buttons for pause, resume, skip, queue, and leave
- Automatic cleanup of playback messages
- Persistent command configuration in `/app/data`
- Docker Compose and Unraid support through one image

## Commands

- `/play query:<song or url>`
- `/sendgps query:<song or url>`
- `/skip`
- `/pause`
- `/resume`
- `/stop`
- `/leave`
- `/queue`
- `/nowplaying`

`/play`, `/sendgps`, and `/nowplaying` show the playback controls. Public playback messages are removed when playback stops, the bot leaves, or the voice channel becomes empty.

## Discord Setup

In the Discord developer portal:

- create a bot user
- invite it with the `bot` and `applications.commands` scopes
- grant `View Channels`, `Connect`, and `Speak`

Privileged intents are not required. Flash105 only uses the `Guilds` and `Voice States` intents.

## Environment

Copy `.env.example` to `.env` and set:

- `DISCORD_TOKEN`: required Discord bot token
- `DISCORD_SERVER_ID`: optional, but recommended for immediate command sync to one server
- `YOUTUBE_REFRESH_TOKEN`: recommended after completing the first-run OAuth flow
- `LOG_LEVEL`: optional, defaults to `INFO`

The Lavalink connection is internal to the image and does not need user configuration. Keep `.env` private and never commit either token.

## YouTube OAuth

YouTube may reject automated playback unless the source plugin is authenticated. Use a dedicated burner YouTube account, not your primary account.

1. Leave `YOUTUBE_REFRESH_TOKEN` empty for the first start.
2. Start Flash105 and open its logs with `docker compose logs -f flash105` or the Unraid **Logs** button.
3. Open the Google device link printed in the `YOUTUBE OAUTH SETUP REQUIRED` section and enter the one-time verification code shown immediately afterward.
4. Approve access using a dedicated burner YouTube account.
5. Save the generated refresh token with the interactive command below (input is hidden).
6. Restart the container. Future starts will log `YouTube OAuth: refresh token configured.` instead of requesting another code.

### Update OAuth after startup

Run these commands from your Compose directory:

```bash
docker compose exec flash105 python -m musicbot.youtube_oauth set
docker compose restart flash105
```

Paste the refresh token at the hidden prompt. It is stored in `/app/data/youtube-refresh-token`, in the existing data volume, and survives container recreation and image upgrades. No rebuild is needed to change the token once your image includes this command. Restarting interrupts playback.

To authorize a different account or recover from an expired/revoked token:

```bash
docker compose exec flash105 python -m musicbot.youtube_oauth reset
docker compose restart flash105
docker compose logs --since 1m -f flash105
```

Follow the new Google link/code, then run `set` and restart again to persist the generated token. Reset deliberately ignores any old environment token.

Use `python -m musicbot.youtube_oauth status` inside the container to check the saved configuration without printing the token. A saved override takes precedence over `YOUTUBE_REFRESH_TOKEN`; `python -m musicbot.youtube_oauth use-env` removes it, taking effect after a restart. Treat the token file and data backups as secrets.

If you prefer `.env`, edit `YOUTUBE_REFRESH_TOKEN` and run `docker compose up -d --force-recreate flash105`. **`docker compose restart` does not reload `.env`.** Remove any saved override with `use-env` first.

Existing installations must first install an image containing this feature: for a local build use `docker compose up --build -d`; for the published image, pull the updated release and recreate the container.

The official plugin documentation explains the flow and its account-risk warning in [Using OAuth Tokens](https://github.com/lavalink-devs/youtube-source#using-oauth-tokens).

## Local Docker

```bash
docker compose up --build -d
docker compose logs -f flash105
```

To stop it:

```bash
docker compose down
```

## Published Image

The release image is `shuaturner/flash105:latest`:

```bash
docker pull shuaturner/flash105:latest
BOT_IMAGE=shuaturner/flash105:latest docker compose up -d
```

## Unraid

Use the single template at `unraid/templates/discord-music-bot.xml`. Set the Discord token, optional server ID, and YouTube refresh token; the template persists runtime data at `/mnt/user/appdata/flash105`.

No second container, custom Docker network, Lavalink config, plugin folder, or port mapping is required.

For an existing Unraid container, open its **Console** and run `python -m musicbot.youtube_oauth set` (or `reset` to request a fresh Google code), then use **Restart**. The same `status` and `use-env` commands are available. When using the template's token field instead, run `use-env` first and **Apply** the template change so Unraid recreates the container with the new environment.

## Publishing

GitHub Actions publishes the combined image using `.github/workflows/docker-publish.yml`. Configure these repository secrets under `Settings` > `Secrets and variables` > `Actions`:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`

Pushes to `main` publish `latest`; version tags publish matching image tags.

Third-party components and licenses are documented in `THIRD_PARTY_NOTICES.md`.
