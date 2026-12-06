# YouTube skills

The 11 repository skills are registered under `.agents/skills/`. Their source files live in
`skills/`; keep sibling skill directories together when using their Python helpers.

- Run `bash scripts/setup-cloud.sh --offline` for the offline discovery and helper checks.
- For live public YouTube research after Cloud setup, use `.venv/bin/yt-dlp` and the anonymous
  options in [README.md](README.md#codex-cloud-setup). If network access is unavailable, use
  supplied transcripts or video metadata.
- A populated personal voice profile belongs outside the checkout. Never commit personal voice
  profiles or copy them into a shared Cloud snapshot.
