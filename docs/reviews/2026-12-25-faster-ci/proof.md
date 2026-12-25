# Proof: faster-ci, seven PRs, 2026-12-25

## What was run
- Each PR's own CI: all checks green on the commits in target.md. Linux 1011 passed, 6 skipped (3.11, 3.12, 3.14); Mac 159 passed, 2 skipped; Windows 154 passed, 7 skipped: the same counts as `main`.
- All seven merged in two different orders: no conflicts.
- Combined on a temporary branch, now deleted: runs 51819239075, 51819446519 and 51820415667 (final configuration, its Mac job never ran). Slowest job 37, 38 and 41 s, against a median of 108 s over 37 green runs since November.
- The split release workflow, with the PyPI and GitHub release steps cut off and the tag fixed to 0.20.0: runs 51818975111, 51819239037, 51819446514, 51820415740 and one earlier, all green. The real upload was not exercised.
- Workflow steps compared before and after for #37 and #38 by script: none lost.
- Per-PR timings are medians of one or two runs, and GitHub's machines vary by 10 s or more.

## Guards mutation-tested
- #34: `install.sh` broken three ways (prompt never read; "no" treated as "yes"; wrong package name). Each time only the tests for that behaviour failed.
- #35 cleanup fixture: `test_onboard_headless.py` then `test_local_hint.py` in one process: 3 failed without it, 37 passed with it. The first CI run of #35 failed for this reason.
- #35 `COLUMNS`: `COLUMNS=80 pytest` on `test_human_batch_prints_each_files_note` fails without the change and passes with it. A Linux probe showed that importing readline exports `COLUMNS=80` to child processes.
- #35 order: three shuffled runs of the whole suite passed, leaving out `test_engine_process.py`, whose tests need file order.

## Tests kept
Tests kept: the existing ones. No new test files.

## Round 1 fixes (one entry per finding)
N1: new `git add --intent-to-add` + `git diff --exit-code HEAD` in publish.yml and ci.yml, both paths | exit codes for clean, new, changed, deleted: 0, 1, 1, 1 (old check: 0, 0, 1, 1; without HEAD: 0, 1, 1, 0), by the fixer for all 16 combinations and repeated by the lead for one path | limit: a new file that .gitignore matches still passes, as before
N2: top-level `permissions: contents: read` in ci.yml | read every step that receives the token | none writes to GitHub
N6: pyproject.toml comment names the command CI runs | read | correct
F1, F2, F4, F7: journal and index reworded; each fix names the PR that proposes it | scripts/check-docs.py | exit 0
F4, test half: the Mac and Windows job's four files, in shuffled order | 4 seeds x 3 runs on windows-latest, run 51828771523 | all passed; `--dist loadfile` took 27 to 29 s against 12 to 14 s
F2, F3, F5, F6, F8, O1, O3: PR descriptions rewritten | numbers recomputed from every finished run | see the pull requests
All seven merged in two orders again: no conflicts, same tree | pytest -n auto --dist loadfile on a Mac | 1013 passed, 4 skipped
