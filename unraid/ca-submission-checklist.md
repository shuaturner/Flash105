# Community Applications Checklist

## Required

- Publish `shuaturner/flash105:latest` for `linux/amd64`.
- Host `unraid/templates/discord-music-bot.xml` on GitHub.
- Create a dedicated Unraid forum support thread and place its URL in the template.
- Add a stable application icon URL.
- Test a clean template installation and an update from the previous two-container release.
- Keep installation, OAuth, and troubleshooting instructions current.

## Submission Notes

- Flash105 is now one self-contained container.
- No ports need to be published.
- `/mnt/user/appdata/flash105` persists runtime command settings and the cipher cache.
- `DISCORD_TOKEN` and `YOUTUBE_REFRESH_TOKEN` are masked template variables.
- A dedicated burner YouTube account is recommended for OAuth.

## References

- [Unraid Community Applications](https://docs.unraid.net/unraid-os/using-unraid-to/run-docker-containers/community-applications/)
- [Docker template XML schema](https://forums.unraid.net/topic/38619-docker-template-xml-schema/)
