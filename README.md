# anyscribe

**Study any reel or video as text.** Turns Instagram reels, YouTube videos, and local audio/video files into structured, searchable markdown, in English, Hindi or Hinglish, browsable in Obsidian.

Built agent-first, with three ways to reach it, in priority order:

- **With your AI agent** (primary) — anyscribe ships as a Claude Code skill that installs itself the first time you run a command like `anyscribe ui` when Claude Code is set up on this machine (or run `anyscribe install-skill`), plus an MCP server (`pip install "anyscribe[mcp]"`, ten tools) for Claude Desktop, Cursor, and any MCP host. Most commands that report results also take `--json`, and the ones that would stop to ask take `--yes` — for agents, CI, and scripts.
- **The web UI** (`anyscribe ui`) — a clean local dashboard at `127.0.0.1:8457` for when you want to see it: paste a URL, watch progress live, browse history, change settings, first-run wizard included.
- **The CLI** (`anyscribe "<url>"`, `anyscribe onboard`) — one command with arrow-key prompts, for when you want your hands on it.

Shared backend, shared state: a transcription started from any surface is visible to all of them.

### Private by default, local-first

- **The Web UI is a local server, not a cloud service.** It runs at `127.0.0.1:8457` on your own machine. No account, no sign-up, no telemetry. There is no "anyscribe.com" backend. If you use Tailscale, you can opt in to opening it from your own other devices (`anyscribe config set tailnet on`, off by default); it stays off the public internet. The dashboard has no login, so anyone on your tailnet can use it while it is shared.
- **Internet is only involved when *you* ask for it:**
  - **Downloading a YouTube or Instagram source** — obvious; you gave it the URL.
  - **Calling an API provider** (OpenAI, Deepgram, ElevenLabs, Sarvam, Groq, OpenRouter) — your audio goes to the provider you picked, and nothing else. Your data stays between you and them.
  - **Installing what you set up** — for example, local transcription installs faster-whisper and onnx-asr and downloads model weights (Parakeet or Whisper) from Hugging Face.
- **Fully offline is available.** Local files + the local provider (`anyscribe local setup --model parakeet-v3`) work with no internet connection. Your audio never leaves your machine. Same pipeline, same output format as the cloud providers.
- **No analytics or telemetry.** Besides the above, anyscribe checks for new versions when you run `anyscribe update --check` or `anyscribe doctor` (through pip's package index, or your git remote if you installed from a cloned repo). A download also upgrades yt-dlp first if your copy is over 60 days old.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: AGPL v3 or later](https://img.shields.io/badge/license-AGPL_v3_or_later-blue.svg)](https://github.com/rishmadaan/anyscribe/blob/main/LICENSE)
[![PyPI](https://img.shields.io/pypi/v/anyscribe.svg)](https://pypi.org/project/anyscribe/)
[![Platforms: macOS, Linux, Windows](https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows-informational.svg)](https://pypi.org/project/anyscribe/)

---

## What you need

- **Python 3.11 or newer** — [python.org](https://www.python.org/downloads/)
- **ffmpeg and yt-dlp** — the installers below put both in place. Installing anyscribe with pip includes yt-dlp and its default extras; install ffmpeg separately (`brew install ffmpeg`, or [ffmpeg.org](https://ffmpeg.org/))
- **Deno or Node 22+ for YouTube** — YouTube makes downloaders solve a small JavaScript puzzle, and yt-dlp runs it on one of these. The installers add Deno when neither is present; with the pip route, `brew install deno` or [deno.com](https://docs.deno.com/runtime/getting_started/installation/). Without one, YouTube downloads warn and may miss formats.
- **Nothing else to transcribe on your own computer:** the local provider (Parakeet v3, or Whisper for Hindi and 95+ other languages) needs no API key and works offline. **Or** an API key for one cloud provider (OpenAI, Deepgram, ElevenLabs, Sarvam, Groq, OpenRouter)

`anyscribe doctor` checks all of this at any time, and the setup wizard checks it for you on first run.

## Install

**macOS / Linux** — installs Python, ffmpeg, yt-dlp, Deno (unless you have Node 22+), and anyscribe, then sets up **desktop mode**: an anyscribe app in `~/Applications` (the Applications folder inside your home folder; on Linux, your app menu), started at login, with the dashboard opened for you:

```bash
curl -fsSL https://raw.githubusercontent.com/rishmadaan/anyscribe/main/install.sh | bash
```

**Windows** (PowerShell) — same, for Windows (the app goes in your Start menu):

```powershell
irm https://raw.githubusercontent.com/rishmadaan/anyscribe/main/install.ps1 | iex
```

Command-line tool only, no app or login item? Add `--no-desktop` (`... | bash -s -- --no-desktop`), or on Windows run `& ([scriptblock]::Create((irm https://raw.githubusercontent.com/rishmadaan/anyscribe/main/install.ps1))) -NoDesktop`. Remove desktop mode later with `anyscribe desktop uninstall`; your transcripts, settings and keys stay.

**Already have Python 3.11 or newer, ffmpeg, and Deno or Node 22+?**

```bash
pip install "anyscribe[tray]"
```

Then start it:

```bash
anyscribe ui                  # opens the web dashboard — guides you through setup
anyscribe desktop install     # optional: the app icon + start at login, like the installer
```

On first launch the web UI opens a full-screen onboarding wizard. It starts with one choice: transcribe **on this computer** (free, private, no API key; it asks what language your audio is in and suggests a model, Parakeet v3 for English and European languages, Whisper Large v3 Turbo for Hindi) or **with a cloud service** (paste the API key, with a Test key button). Then confirm your workspace, done. Prefer the terminal? `anyscribe onboard` does the same thing with arrow keys, and `anyscribe onboard --provider openai --api-key "$OPENAI_API_KEY" --yes --json` does it headlessly for agents and CI.

> **Windows:** if `anyscribe` isn't recognized, use `python -m anyscribe ui`.

![The anyscribe web UI — paste a URL, watch progress, browse your transcripts](https://raw.githubusercontent.com/rishmadaan/anyscribe/main/landing/assets/scribe-ui.png)

Then transcribe something:

```bash
anyscribe "https://www.youtube.com/watch?v=VIDEO_ID"   # always quote URLs — shells break on ? and &
anyscribe /path/to/podcast.mp3
```

## Docs

| Start here | What it covers |
|------------|----------------|
| **[Use it from your AI agent](https://github.com/rishmadaan/anyscribe/blob/main/docs/user/agents.md)** | The primary path — Claude Code skill and MCP setup, what your agent can drive |
| [Getting started](https://github.com/rishmadaan/anyscribe/blob/main/docs/user/getting-started.md) | Install to first transcript, step by step |
| [Commands](https://github.com/rishmadaan/anyscribe/blob/main/docs/user/commands.md) | Every command and flag, with examples |
| [Providers](https://github.com/rishmadaan/anyscribe/blob/main/docs/user/providers.md) | The seven providers compared — accuracy, cost, languages |
| [Configuration](https://github.com/rishmadaan/anyscribe/blob/main/docs/user/configuration.md) | Every setting, where it lives, what it changes |
| [Troubleshooting](https://github.com/rishmadaan/anyscribe/blob/main/docs/user/troubleshooting.md) | Common errors and plain-English fixes |
| [Discussions](https://github.com/rishmadaan/anyscribe/discussions) | Questions, ideas and what you built with anyscribe |
| [Changelog](https://github.com/rishmadaan/anyscribe/blob/main/CHANGELOG.md) | What changed in each release, and whether you need to do anything |

For contributors: [CLAUDE.md](https://github.com/rishmadaan/anyscribe/blob/main/CLAUDE.md), [AGENTS.md](https://github.com/rishmadaan/anyscribe/blob/main/AGENTS.md), and [docs/building/](https://github.com/rishmadaan/anyscribe/tree/main/docs/building/).

## Development

```bash
git clone https://github.com/rishmadaan/anyscribe.git
cd anyscribe
pip install -e ".[dev]"

ruff check src/          # lint
ruff format src/         # format
pytest                   # test
```

## Upgrading from `anyscribecli`

The package, command, and app folder were renamed (the `scribe` and `ascli` commands still work as permanent aliases). After `pip install --upgrade anyscribe`, run `anyscribe migrate` once — it moves your config and API keys from `~/.anyscribecli/` to `~/.anyscribe/` without overwriting anything. Add `--dry-run` to preview first.

## License

Copyright (c) 2026 Rishabh Madaan. Licensed under the
[GNU Affero General Public License v3.0 or later](LICENSE) (`AGPL-3.0-or-later`),
with no warranty. You may use, modify, and redistribute anyscribe, including
commercially, under those terms. Modified versions used over a network must
offer their corresponding source to interacting users as required by AGPL.

This release uses AGPLv3 or later; previously published MIT releases keep their
original permissions. Third-party components retain their own licenses;
see [NOTICE](NOTICE). Your transcripts are not automatically AGPL-licensed.
See [CONTRIBUTING.md](CONTRIBUTING.md) for source builds and distribution guidance.
