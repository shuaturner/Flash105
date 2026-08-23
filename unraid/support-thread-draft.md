# Unraid Support Thread Draft

## Flash105

Flash105 is a self-contained Discord music bot with YouTube search, direct URL playback, queues, and Discord playback controls. The bot, Lavalink, YouTube source plugin, and cipher service are included in one container.

### Requirements

- a Discord bot token
- an optional Discord server ID for faster command sync
- a dedicated burner YouTube account for the first-run OAuth flow

### Links

- [Docker Hub](https://hub.docker.com/r/shuaturner/flash105)
- [GitHub](https://github.com/shuaturner/Flash105)

### Setup Notes

- Install only `shuaturner/flash105:latest`.
- No host ports or companion containers are required.
- Keep the `/app/data` appdata mapping so runtime settings persist.
- Keep Discord and YouTube tokens private.

### Support Requests

Please include the Unraid version, image tag, relevant Flash105 logs with tokens removed, and whether the issue affects startup, voice joining, track resolution, or audio playback.
