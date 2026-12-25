# Fix plan, round 1

Repository changes, each on its own PR branch. Nothing else changes.

**ci/release (#38), N1.** The "committed output is current" checks see only tracked files, so a new, uncommitted file passes and is then missing from the package. Make them see new files with git's own primitive: `git add --intent-to-add -- <path>` before the existing `git diff --exit-code -- <path>`. Do it for both paths (`src/anyscribe/web/static` and `landing/docs`) in publish.yml, and for the same two checks in ci.yml, so a pull request shows it before a release does. One short comment, once per file, says why.

**ci/uv (#36), N2.** Not a defect today (the repository's default token is read-only), but the file should not depend on a settings page once an outside action runs in it. Add top-level `permissions: contents: read` to ci.yml. Nothing in ci.yml writes to GitHub.

**ci/xdist (#35).**
- N6: the pyproject.toml comment names the command CI runs, `pytest -n auto --dist loadfile`.
- F1: the journal entry and its `_index.md` row must be true whichever of the other PRs merge. Say what was found, and name the PR that proposes each fix (#32 Mac lookup, #33 npm audit, #34 installer tests, #35 parallel tests, #36 uv, #37 package job, #38 release checks). Drop "with a run under a minute there is little left to save"; the reason for not skipping jobs is that it trades coverage for time.
- F2: the npm row. The delay comes and goes: since 2026-11-13 the step took 26 to 51 s in most runs and 5 to 12 s in the rest; before that it was usually 2 to 8 s. Without the audit: 3 s.
- F4: say that the desktop job uses plain `-n auto`, which does spread one file's tests across workers, and why (two of its four files hold most of the time). The lead is testing that order on Windows separately.
- F7: "3 of 58" counts pull request runs from 2026-10-01 to 2026-12-25. Say so.
- Blacksmith and Depot: "while the repository is under a personal account".

Not fixed: N3, N4, N5, O2, F6, F8 (see review-log.md). F3, F5, O1, O3 and the PR-text half of F2 are in the PR descriptions; the lead does those.
