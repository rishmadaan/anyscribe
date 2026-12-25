~~~~~~
# Correctness review, faster-ci, seven PRs, round 1

## 1. Verdicts
| PR | Verdict |
|---|---|
| #32 mac-dns | GOOD TO GO, no findings |
| #33 npm-audit | GOOD TO GO, no findings |
| #34 installer-waits | GOOD TO GO, no findings |
| #35 xdist | GOOD TO GO (O2 is an optional nit) |
| #36 uv | GOOD TO GO; O1 is a wording fix in the PR description |
| #37 split-package | GOOD TO GO (O3 is a wording nit) |
| #38 release | GOOD TO GO. The real PyPI upload stays unproven until the next release, as the PR says |

No blockers and no should-fix findings.

## 2. Findings

**O1, nit, CONFIRMED. #36 description, line 2.** The claimed saving is larger than its runs show.
- It says 5.2 h -> 4.4 h of runner time.
- Per-job times over the PR's two attempts, against the baseline medians, give about 4.7 to 4.8 h:

| Job | Baseline | Attempt 1 / attempt 2 |
|---|---|---|
| Windows | 86 s | 54 / 55 s |
| Mac | 76 s | 65 / 56 s |
| Python 3.11 | 94 s | 105 / 111 s |
| Python 3.12 | 98 s | 98 / 106 s |
| Python 3.14 | 106 s | 93 / 99 s |

- 4.4 h fits only if about 15 s per Linux job is counted (my inference). The same description says that Linux gain "stayed within the noise".
- Fix: write "about 4.7 hours measured", or say the figure adds the install-step saving on Linux.

**O2, nit, PLAUSIBLE. #35, `tests/test_tray.py::test_instance_lock_excludes_second_process` and `tests/test_batch_timeout.py::test_timeout_marks_slow_url_failed_and_continues`.** These have the thinnest timing margins now that other workers compete for CPU.
- Lock test: the first child holds the lock for 2 s, and the second must start Python and try the lock inside that window. If it is late it prints "got" and the test fails.
- Batch test: the "fast" URL must finish inside a 0.1 s limit.
- I could not make either fail: 40 loops of 16 timing-sensitive tests, 4 at a time, at lowest priority, machine load 45 to 60.
- What would settle it: a red run on a hosted runner naming one of them.
- Fix only if that happens: hold the lock 10 s and kill the first child, or raise the limit to 0.5 s. Not a reason to hold the PR.

**O3, nit, CONFIRMED. #37 description, line 2.** "65 -> 55 minutes of waiting" uses the 17 s of moved steps. The measured gain in line 1 (106 s -> 100 s) gives about 3.6 minutes over 36 runs. Line 1 explains the gap; line 2 should say it is step-based.

## 3. Answers

**a. #34**
- **Hang:** no, it is bounded. I changed the Deno prompt text so the helper never recognises it, and separately added a second `[Y/n]` prompt. Each affected test failed loudly at 60 s and printed the output so far. The cost is 60 s per affected test.
- **Missed prompt:** no. Output accumulates, so a prompt split across reads is still found. An answer sent before `read` starts waits in the terminal buffer.
- **Pass while broken:** I tried five breakages of `install.sh`.
  - Four were caught: "no" treated as yes; Deno prompt never read; Python answer forced to no; read returning at once.
  - One was not: the Python prompt printed but never read, defaulting to yes. `main`'s old test misses it too, so this is not a regression. proof.md's "prompt never read" holds for the Deno prompt only.
- **Linux script(1):** traced and read from CI, not run by me.
  - The command shape (`-qec "bash harness" /dev/null`) is unchanged.
  - The helper reads a pipe, not the terminal itself, so Linux's end-of-terminal read error cannot reach it.
  - With `-e`, a harness killed by signal 9 appears as exit 137, so it is not mistaken for the watchdog.
  - Whole Linux suites finished in 14 to 18 s in the combined run, so no 60 s timeout is being hit there.

**b. #35**
- **monkeypatch:** no bad interaction. The fixture is set up before a test's monkeypatch and torn down after it.
- **Module-scoped fixtures:** there is only one (`engine`). It does not change `os.environ`, and it uses its own home folder.
- **Real processes:** they get their own HOME. The cleanup deletes only `.env` and `config.yaml` inside the per-worker temporary home, never the real one.
- **Guards re-proved:**
  - Without the fixture, 3 failed and 34 passed; with it, 37 passed.
  - `COLUMNS=80` fails the named test on `main` and passes on `all-seven`.
- **Leaks still there** (I recorded files, four module flags, `providers/local.py` caches and threads after every test):
  - the default vault's starter files, from one local-onboarding test
  - `_app_home_migrated` and `_js_runtime_warned` staying true
  - three leftover background threads
- **Do they matter:** not in anything I ran.
  - 12 full runs with files in random order: all 1013 passed, 4 skipped.
  - 10 full `loadfile` runs at 2, 3 and 4 workers: all green.
- **Desktop job** (no `loadfile`): 12 runs at `-n 4` and 6 fully shuffled runs, all green.
- **Ports:** every real bind in the tests uses a free port. The remaining gap between choosing a port and using it is negligible.
- **Timing-sensitive tests:** the two in O2, plus the two 0.2 s grace tests in `test_engine_process.py`. The sleeps in the config and tailnet lock tests err on the safe side.

**c. Skips and dependencies**
- Nothing newly skipped or missing. The collected test list is identical on `main`, #32, #34, #35, #36 and `all-seven`.
- Windows' 7 and Mac's 2 skipped tests are the same tests, by name, on `main`, #35, #36 and the combined run.
- Linux is 1011 passed, 6 skipped everywhere. Its logs do not print skip reasons. The conditions in the code account for exactly six: three OS-only tests, Pillow, numpy, and the opt-in network test.
- Python 3.12 packages under pip (#35) and uv (#36) are the same versions. The only differences are xdist and its helper, plus `build`, which pip installs in a separate step.

**d. #36**
- **Rehearsal:** it still makes its own `python3 -m venv` and installs with pip. After #37 it runs in a job with no uv at all.
- **Build step:** `python -m build` works from the uv environment, and the source package lists its contents explicitly, so `.venv` cannot leak in.
- **Tests that look for pip:** they mock that check, so uv's pip-less environment does not change their path.
- **Interpreters:** the logs show the runner's own 3.11.18, 3.12.16 and 3.14.11.
- **Small coverage loss:** CI no longer installs the `[tray]` extra with pip on Mac and Windows. I would accept it.
- **Token:** the new action receives the default GitHub token, which is read-only in this repo. It is pinned to the commit that tag v10.4.2 points to, and its code checks uv's checksum before use.

**e. #37 and #38**
- No check lost. Every old step is present.
- `publish` needs all three jobs, with no `continue-on-error` or `if: always()`, so a failed, cancelled or skipped check stops the release.
- The tag check now runs before the build instead of after it, still ahead of the upload.
- The upload builds from a clean checkout of the same tag, which is slightly safer than building in the folder where tests ran.
- Permissions got tighter: only `publish` holds write and upload rights; before, every step did.
- The rehearsal workflow on the final configuration (run 51820415740, commit 50b008b64) differs from the merged `publish.yml` only in name, trigger, permissions, fixed tag and the two removed publishing steps.
- 60 random merge orders of the seven PRs: no conflicts, all producing the exact `all-seven` tree.

**f. Numbers**
- **Baselines** recomputed from GitHub over 37 green runs:

| Job | My median |
|---|---|
| Python 3.14 | 106 s |
| Windows | 86 s |
| Mac | 76 s |
| Frontend | 54 s |
| Release (5 runs) | 155 s |

- All match. The window has 36 runs and 5.1 h. The slowest Python job per run is really 108 s; the PRs use 3.14's median, 106 s.
- **The 35 s test:** confirmed at 35.7 s in `main`'s Mac log.
- **Results:** #33, #34, #35 and #37 headline times match. #32 (Mac 41 s) and #36 (Mac 65 s) quote only the first attempt. With the rerun the medians are 34 s and about 61 s, so both undersell.
- #35 is one run, although it says "median of this PR's own runs".
- **Combined 37, 38 and 41 s:** confirmed. At least the 38 s run's commit used `worksteal` in its release workflow. Only the 41 s run is the final `loadfile` setup, and its Mac job was cancelled after waiting 7 minutes. So the final combined setup has no finished Mac run.
- **#38's 1m36s and 1m14s:** reasonable estimates. They leave out any wait for a runner between the checks and `publish`.

## 4. Not checked, and what I inspected
**Not checked:**
- The real PyPI upload and GitHub release.
- Linux script(1) and Windows behaviour first-hand (I had only this Mac; CI logs used instead).
- Long-run flake rate on hosted runners. The final parallel setup has about 7 green Linux suite runs there.
- One of my stress loops, at the lowest macOS priority, finished no runs in 10 minutes. I stopped it, and it counts as no evidence.
- I ran past the 20-minute budget, mostly because of that loop.

**Inspected:** all seven diffs and descriptions, both workflows before and after, `release.sh`, `rehearse-migration.sh`, `conftest.py`, the installer tests, the timing-sensitive tests, and GitHub runs, logs, caches and token settings. The full suite and lint passed on each PR branch alone and on `all-seven`; the docs gate also passed on `all-seven`.

**State left behind:** the probe clone is clean, on `all-seven`, with my scratch folder removed. Nothing was changed on GitHub.
~~~~~~
