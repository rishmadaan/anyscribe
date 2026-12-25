# What changed and why

Seven independent pull requests, each against `main`, meant to merge alone or together in any order.

- #32 mac-dns: the shared test HTTP server skips `socket.getfqdn` (about 35 s on GitHub's Mac runners) and polls shutdown every 0.02 s.
- #33 npm-audit: `npm ci --no-audit --no-fund` in ci.yml and publish.yml.
- #34 installer-waits: installer tests answer the prompt when it appears instead of after fixed sleeps.
- #35 xdist: `pytest -n auto --dist loadfile` in ci.yml and publish.yml (desktop job: `-n auto`), a new dev dependency, an autouse fixture that undoes saved keys and config after each test, `COLUMNS`/`LINES` cleared, a journal entry.
- #36 uv: CI (not the release) installs with uv in a venv, through `astral-sh/setup-uv` pinned to a commit.
- #37 split-package: package build and migration rehearsal move to their own job, same three Python versions.
- #38 release: publish.yml's checks run as three jobs beside each other; `publish` needs all three.

Decisions already made: no path-based skipping of checks, no cancelling of superseded runs, no move to Blacksmith or Depot (both need an organization-owned repository). `main` has no branch protection.

`python -m pip install build` stays in the `python` job after #37 on purpose, so #36 and #37 merge without a conflict; it can go once both are in.

## Assumptions

- Runners are GitHub's standard hosted ones, for a public repository.
- Releases start only from `scripts/release.sh`, which pushes the commit and the tag together.
- limit: the cleanup fixture assumes no module-wide fixture seeds `.env` or `config.yaml` in the shared fake HOME (N4).
- limit: two tests assume a runner is not stalled for about 2 s at one instant (O2).
- limit: the "committed output is current" checks do not see a new file that `.gitignore` matches (N1).
