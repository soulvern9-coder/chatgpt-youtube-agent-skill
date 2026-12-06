# The YouTube agent skill

Eleven ChatGPT skills that run a YouTube channel. Free, MIT, no signup, no API key, nothing to
connect.

One of them writes your script off 21 hook formulas and scores the hook before you waste a take on
it. One lints the title and the thumbnail as a single pairing, because writing them separately is
why half of your click surface says the same thing twice. One reads your audience-retention export
and tells you the exact second people left and what you were saying when they did. One turns a
transcript into an edit decision list. One finds the Shorts already hiding inside a long video. One
goes and finds what is working in your niche and ranks it by how far each video beat its own
channel, not by how big the channel is.

**Nothing gets published until you do it.** These skills write. You upload.

## Use in Codex

Open a checkout of this fork in Codex. The 11 entries in `.agents/skills` point to the canonical
folders in `skills/`. Codex can discover them from the checkout without a global install.
On Windows checkouts where Git materializes symlinks as plain files, use the global install below
or enable Windows symlink support and clone with `git -c core.symlinks=true clone ...`.

To install the skills globally from a Bash shell:

```bash
git clone https://github.com/soulvern9-coder/chatgpt-youtube-agent-skill
mkdir -p ~/.codex/skills
cp -r chatgpt-youtube-agent-skill/skills/yt-* ~/.codex/skills/
```

Keep the skill folders together. Chapters and retention share the transcript parser, and viral
research shares the hook formulas.

## Codex Cloud setup

Connect this repository on `main` and select Python 3.12 or newer. From the checkout directory,
run this as the environment setup command for live YouTube research:

```bash
bash scripts/setup-cloud.sh
```

This creates a repository-local `.venv`, installs the pinned `yt-dlp` package with its JavaScript
challenge-solver dependency, and runs the offline checks. Activate the environment with
`source .venv/bin/activate` in a shell or call `.venv/bin/yt-dlp` directly. To validate the six
local helpers without downloading any packages, run:

```bash
bash scripts/setup-cloud.sh --offline
```

For live research, put a supported Node runtime on `PATH` (Node 24 is recommended here) and pass
`--js-runtimes node`. FFmpeg is optional for listing videos and saving raw WebVTT captions. Install
it if you need subtitle conversion or media post-processing. For example:

```bash
.venv/bin/yt-dlp --ignore-config --no-cookies --no-cookies-from-browser \
  --js-runtimes node --flat-playlist --playlist-end 12 --dump-single-json \
  'https://www.youtube.com/@stanford/videos'

.venv/bin/yt-dlp --ignore-config --no-cookies --no-cookies-from-browser \
  --js-runtimes node --skip-download --write-subs --write-auto-subs \
  --sub-langs en --sub-format vtt 'https://www.youtube.com/watch?v=UF8uR6Z6KLc'
```

Agent-phase network access is separate from setup-phase network access. If your Cloud policy
blocks YouTube or its caption and video hosts, supply downloaded transcripts or a JSON list of
public video metadata. Omit entries whose view counts are missing before ranking with `swipe.py`.
YouTube may rate-limit or withhold captions from some environments even when internet access is
enabled. The workflows use public data and need no account, cookies, or paid API.

## The eleven

| skill | what it does |
|---|---|
| `yt-script` | writes the script off 21 hook formulas, scores the hook |
| `yt-package` | title and thumbnail linted as one pairing |
| `yt-viral` | finds what is working in your niche, ranked by channel-relative lift |
| `yt-retention` | reads your retention export, names the second people left |
| `yt-edit` | transcript to an edit decision list, dead air flagged |
| `yt-plan` | the week's upload schedule |
| `yt-comment` | drafts replies in your voice |
| `yt-seo` | description, tags, and search surface |
| `yt-chapters` | chapter markers off the transcript |
| `yt-shorts` | finds the Shorts hiding in a long video |
| `yt-audit` | reads a channel and says what is actually wrong |

## Your voice

Keep your populated `voice.md` outside the checkout at `~/.codex/youtube/voice.md`. The public
`templates/voice.md` is an empty profile template. Six skills explicitly look for the personal
profile: audit, comment, package, plan, script, and SEO. Your local file does not follow the repo
into Cloud. Provide it only in a private task or approved private environment if you want Cloud
to use it. Keep personal profiles out of commits and shared environment snapshots.

## The tools

Six dependency-free Python scripts, no packages to install: `hookscore.py`, `title.py`,
`deadair.py`, `chapters.py`, `retention.py`, `swipe.py`.

MIT.
