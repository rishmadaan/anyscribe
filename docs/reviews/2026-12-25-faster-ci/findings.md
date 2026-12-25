## report-neon-r1.md

~~~~~~
## 1. Verdict per PR

- **#35 (xdist):** GOOD TO GO (one non-blocking should-fix on the cleanup fixture's scope/hiding behavior, and one comment nit).
- **#36 (uv):** CONDITIONAL on adding top-level `permissions: contents: read` to [ci.yml](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:1) (or proving the repository's default `GITHUB_TOKEN` is read-only) and explicitly setting `enable-cache` on `astral-sh/setup-uv`.
- **#38 (release):** CONDITIONAL on checking untracked files in `frontend`'s static-bundle gate (and `python`'s docs gate) so `publish` cannot ship a bundle missing newly added static files.

---

## 2. Findings

**N1.** `should-fix` | `CONFIRMED` | **PR #38** | [publish.yml:70](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/publish.yml:70), [publish.yml:43](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/publish.yml:43)
- **What goes wrong:** `git diff --exit-code` inspects tracked files only and ignores untracked files. Concrete scenario: someone adds a new static asset in `ui/public/` (for example an icon or manifest referenced at runtime) and forgets to `git add` the rebuilt copy in `src/anyscribe/web/static/`. Because existing tracked files and JS/CSS hashes in `src/anyscribe/web/static/` do not change, `npm run build` emits the new file as untracked and `git diff --exit-code -- src/anyscribe/web/static` exits `0`. In the old single-job workflow, `python -m build` ran in the same workspace right after `npm run build`, so hatchling still packaged that file into the wheel and sdist. After #38, `publish` builds from a fresh `actions/checkout@v7` without running `npm run build`, so the new asset is silently omitted from the published package. The same untracked-file gap applies to `git diff --exit-code landing/docs` at [publish.yml:43](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/publish.yml:43) for newly generated doc HTML files included in the sdist.
- **Smallest fix:** Replace both checks with a check that catches untracked files too, e.g.:
  ```bash
  git status --porcelain -- src/anyscribe/web/static | tee /dev/stderr | (! grep -q .)
  ```
  (or `test -z "$(git status --porcelain -- src/anyscribe/web/static)"`, and the same for `landing/docs`).

**N2.** `should-fix` | `PLAUSIBLE` | **PR #36** | [ci.yml:1-8](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:1-8), [ci.yml:20-24](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:20-24), [ci.yml:130-136](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:130-136)
- **What goes wrong:** [ci.yml](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:1) has no top-level `permissions:` block, while #36 introduces a new third-party action (`astral-sh/setup-uv`, which defaults its `github-token` input to `${{ github.token }}`) and downloaded binary (`uv`) into `python` and `desktop-platforms`. On `push` to `main` (and same-repo PRs), if the repository's GitHub Actions default workflow permissions are set to read-and-write, write-scoped `GITHUB_TOKEN` credentials reach `setup-uv` and `uv` (which never had them before). [proof.md](~/.review-runs/2026-12-25-faster-ci/packet/proof.md:1) does not verify the repository's default workflow permissions.
- **What would settle it:** Checking the repository's Actions default token permissions (`gh api repos/rishmadaan/anyscribe/actions/permissions/workflow`).
- **Smallest fix:** Add top-level `permissions:\n  contents: read` to [ci.yml](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:7), matching [publish.yml:7-8](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/publish.yml:7-8).

**N3.** `should-fix` | `PLAUSIBLE` | **PR #36** | [ci.yml:20-24](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:20-24), [ci.yml:130-136](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:130-136)
- **What goes wrong:** `enable-cache` is omitted on `astral-sh/setup-uv`. Depending on `v10.4.2`'s default (`auto` vs `false`), GitHub Actions cross-run caching of `UV_CACHE_DIR` may silently be enabled or disabled. If cross-run caching is active, `uv` reuses previously built wheels from cache for sdist-only transitive dependencies, which can hide a source-build breakage (for example a broken C/Rust extension build against updated build backends or runner headers) that fresh `pip install` users will hit. (Additionally, `ci.yml` no longer exercises `pip install` for `[mcp]` or `[tray]`; `[mcp]` is only checked with `pip` in `publish.yml` at tag time, and `[tray]` is never installed with `pip` anywhere in CI.)
- **What would settle it:** Inspecting `action.yml` in `astral-sh/setup-uv` at commit `36300bab3f61b84e19f32b6bd26b7897f3c7e951` or a CI run log to confirm whether `setup-uv` saves/restores a GitHub Actions cache.
- **Smallest fix:** Set `enable-cache: false` explicitly if cross-run cache is not needed (fast PyPI wheel downloads on ephemeral runners with local hardlinking still work), or set `enable-cache: true` explicitly so the caching behavior is deliberate and visible.

**N4.** `should-fix` | `CONFIRMED` | **PR #35** | [tests/conftest.py:83-94](~/.review-runs/2026-12-25-faster-ci/repo/tests/conftest.py:83-94)
- **What goes wrong:** `_leave_no_keys_or_config` is a function-scoped autouse fixture that restores `os.environ` and unconditionally unlinks `_ISOLATED_HOME/.anyscribe/.env` and `_ISOLATED_HOME/.anyscribe/config.yaml` after every test. Two concrete issues:
  1. If a future module- or class-scoped fixture seeds `_ISOLATED_HOME/.anyscribe/.env` or `config.yaml` once for a module, `_leave_no_keys_or_config` deletes it at the end of the first test, breaking the second test in that module.
  2. It silently masks leaking tests (or unintended production writes to `os.environ`, `.env`, or `config.yaml`) while leaving other files under `_ISOLATED_HOME/.anyscribe/` (such as `desktop.json`, `sessions/`, or logs) uncleaned, so any un-isolated test writing those files can still cause worker-dependent flakes under xdist.
- **Smallest fix:** Isolate `paths` / `monkeypatch` in the leaking onboarding test(s) directly, or if keeping the fixture as a backstop, only unlink `.env`/`config.yaml` if they did not exist before the test started (and only rewrite `os.environ` keys whose values actually changed rather than calling `os.environ.update(env)` on every test).

**N5.** `nit` | `PLAUSIBLE` | **PR #36** | [ci.yml:16-24](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:16-24), [ci.yml:126-136](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:126-136)
- **What goes wrong:** Both `python` and `desktop-platforms` run `actions/setup-python@v7` and then pass `python-version:` to `astral-sh/setup-uv` with `activate-environment: true`. Either `actions/setup-python@v7` is redundant work (if `setup-uv` downloads and uses `python-build-standalone`), or `python-version:` on `setup-uv` is redundant (if `uv venv` simply reuses `setup-python`'s interpreter).
- **What would settle it:** Checking the `setup-uv` step log in a CI run to see whether it invokes `uv python install` or points `.venv` at `hostedtoolcache`.
- **Smallest fix:** Drop `python-version:` from `setup-uv` if you want GitHub's `setup-python` interpreter, or drop `actions/setup-python@v7` if you want `setup-uv`'s managed Python.

**N6.** `nit` | `CONFIRMED` | **PR #35** | [pyproject.toml:68](~/.review-runs/2026-12-25-faster-ci/repo/pyproject.toml:68)
- **What goes wrong:** The inline comment reads ``# `pytest -n auto`: one worker per CPU (CI)``, omitting `--dist loadfile`. A developer copying that command locally runs with xdist's default `--dist load`, which can split `tests/test_engine_process.py` across multiple workers (spawning multiple engine processes instead of one).
- **Smallest fix:** Update the comment to ``# `pytest -n auto --dist loadfile`: one worker per CPU (CI)``.

---

## 3. Answers to Questions

### a. PR #38 (`publish.yml` split)

- **Can `publish` run when `python`, `frontend`, or `migration` failed, was cancelled, or was skipped (including partial re-runs)?**
  No. `publish` declares `needs: [python, frontend, migration]` ([publish.yml:85](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/publish.yml:85)) with no custom `if:` expression, so GitHub Actions applies the implicit `if: success()` condition. Every job in `needs` must finish with status `success`; if any of the three fails, is cancelled, or is skipped, `publish` is skipped.
  - On **"Re-run failed jobs"**, GitHub re-runs the failed/cancelled upstream job(s) plus downstream `publish`, reusing `success` results of the other upstream jobs from the prior attempt; `publish` still runs only if all three are `success`.
  - On **"Re-run a single job"**, re-running one upstream job re-runs it plus `publish` only if the other two needed jobs are `success`; re-running `publish` itself cannot bypass a failed, cancelled, or skipped upstream job.
  - One minor partial-rerun nuance compared to the old single job: if `frontend` fails and is re-run hours or days later via "Re-run failed jobs", `python` and `migration` are not re-executed against current PyPI dependencies (they passed against the same git tag commit earlier, just at an earlier point in time).

- **Did the split change what gets built and uploaded compared with the old single job (for example the web bundle)?**
  - When `src/anyscribe/web/static` and `landing/docs` in git are completely in sync with `npm run build` and `scripts/build-docs.py`, the built wheel and sdist are identical: [pyproject.toml:99-111](~/.review-runs/2026-12-25-faster-ci/repo/pyproject.toml:99-111) packages `src/anyscribe` (wheel) and `/src`, `/landing`, etc. (sdist), and Vite's `emptyOutDir: true` ([vite.config.ts:31-32](~/.review-runs/2026-12-25-faster-ci/repo/ui/vite.config.ts:31-32)) ensures modified hashed bundles delete the old tracked files, which `git diff --exit-code` catches.
  - **Where it DOES change (N1):** In the old single job, `python -m build` ran in the same workspace after `npm run build` and `build-docs.py`, so any brand-new **untracked** file created in `src/anyscribe/web/static/` or `landing/docs/` was still packaged into `dist/` even though `git diff --exit-code` exited `0`. After #38, `publish` builds from a fresh `actions/checkout@v7`, so untracked build outputs are silently omitted from the uploaded package.
  - Also, `publish` now runs `Verify version matches tag` before `Build package` (failing fast before building) and does not run `pip install --upgrade pip` before `pip install build` (benign).

- **Are the permissions right for PyPI trusted publishing and creating the GitHub release?**
  Yes. Top-level `permissions: contents: read` ([publish.yml:7-8](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/publish.yml:7-8)) restricts `python`, `frontend`, and `migration` to read-only access (an improvement over the old single job, where `npm ci`, `pytest`, and `pip install` all ran with write permissions). The `publish` job sets `contents: write` (sufficient for `gh release create` with `GITHUB_TOKEN`) and `id-token: write` (required for `pypa/gh-action-pypi-publish@release/v1` OIDC trusted publishing and attestations). PyPI Trusted Publishing binds to repository, workflow filename (`publish.yml`), and optional environment (none here), all unchanged from before (and the job ID `publish` is also unchanged).

### b. PR #35 (`pytest-xdist` + `tests/conftest.py`)

- **Can the cleanup fixture in [tests/conftest.py:83-94](~/.review-runs/2026-12-25-faster-ci/repo/tests/conftest.py:83-94) break or hide anything?**
  - **Can it touch the developer's real home or keys?** No. `_ISOLATED_HOME` is created via `tempfile.mkdtemp(prefix="ascli-test-home-")` at `conftest.py` import time ([tests/conftest.py:25](~/.review-runs/2026-12-25-faster-ci/repo/tests/conftest.py:25)), before `anyscribe` is imported, and the fixture unlinks only inside `_ISOLATED_HOME/.anyscribe/`.
  - **What it can break:** Any future module- or session-scoped fixture that writes `.env` or `config.yaml` into `_ISOLATED_HOME/.anyscribe/` will have those files deleted after the first test runs (N4).
  - **What it can hide:** Tests that forget to isolate `paths` or `monkeypatch` (or production code that unexpectedly mutates `os.environ` or writes `.env`/`config.yaml`) are silently wiped clean after each test instead of failing isolation checks, while other files leaked into `_ISOLATED_HOME/.anyscribe/` (e.g. `desktop.json`, `sessions/`, logs) are not cleaned and can still cause cross-test flakes.

- **Does `--dist loadfile` really keep [tests/test_engine_process.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_engine_process.py:1-130)'s order guarantee?**
  Yes. In `pytest-xdist` (`>=3.6`), `--dist loadfile` (`LoadFileScheduling`, a subclass of `LoadScopeScheduling`) groups all collected tests by file path (`nodeid.split("::")[0]`), preserves their exact collection order within the file, assigns the whole file atomically to a single worker, and does not steal or split items across workers. All four tests sharing the module-scoped `engine` fixture run sequentially on one worker with `test_closing_stdin_stops_the_engine` last. (Caveat: this only holds when `--dist loadfile` is passed; see N6.)

- **The desktop job uses plain `-n auto`: is that safe?**
  Yes, for the four files currently listed ([ci.yml:143](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:143): `test_desktop.py`, `test_launcher.py`, `test_tray.py`, `test_autostart_route.py`). All four use function-scoped fixtures only, have no cross-test ordering dependencies, isolate files under `tmp_path` plus per-worker `_ISOLATED_HOME`, mock `launchctl`/browsers/ports for fixed ports like `8457`/`9000`, and bind real sockets to ephemeral port `0`. Using plain `-n auto` (`--dist load`) here also lets tests from the two large files (`test_desktop.py`, `test_tray.py`) spread across workers instead of bottlenecking on one worker. Two minor pre-existing timing nuances are slightly more exposed under parallel CPU load on 2-4 core runners, though not blockers: `_free_port()` in [tests/test_tray.py:31-36](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_tray.py:31-36) has a tiny ephemeral-port TOCTOU window, and two concurrency tests in [tests/test_tray.py:974-1015](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_tray.py:974-1015) rely on a `0.2` s wait for a spawned thread to reach a lock.

### c. PR #36 (`uv` in `ci.yml`)

- **Supply-chain risk of the pinned action and pinned `uv` version:**
  - Pinning `astral-sh/setup-uv` to a full 40-character commit SHA (`36300bab3f61b84e19f32b6bd26b7897f3c7e951`) blocks tag-retargeting attacks on the action repository, and pinning `version: "0.13.17"` avoids pulling unreviewed `latest` binaries. `publish.yml` does not use `setup-uv`, keeping the release workflow free of this dependency.
  - Remaining risks: (1) adds Astral (`setup-uv` JS action, `uv` Rust binary, and potentially `python-build-standalone` per N5) to CI's trust base; (2) if `0.13.17` is not in `setup-uv`'s bundled checksum table (no explicit `checksum:` input is set), checksum verification falls back to the `.sha256` hosted alongside the binary on GitHub Releases; (3) [ci.yml](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml:1) lacks `permissions: contents: read` (N2), so `setup-uv`'s default `github-token` input could receive write permissions on `push: main` depending on repo settings.

- **Can the `uv` cache be poisoned from a pull request?**
  No cross-branch or cross-PR poisoning is possible under the current triggers. `ci.yml` uses `pull_request` (not `pull_request_target`), GitHub's standard hosted runners are ephemeral single-use VMs (no local disk persistence across jobs), and if GitHub Actions cross-run caching is active, GitHub scopes caches written during a PR strictly to `refs/pull/<n>/merge`: neither `main` nor other PRs can read a PR's cache, and `publish.yml` does not use `setup-uv`. A fork PR (once approved to run) can only poison its own PR cache scope or churn the shared 10 GB repo cache quota to evict warm caches (a performance-only DoS).

- **Can the `uv` cache serve stale packages that hide a break `pip` users would hit?**
  - For **new package versions / yanked releases**: No (beyond PyPI's short HTTP `Cache-Control` TTL of minutes). Without `--offline`, `uv pip install -e ".[dev,mcp]"` still queries/revalidates PyPI's Simple Index and verifies wheel SHA-256 hashes against the live index.
  - For **sdist-only dependencies and installer/resolver divergence**: Yes, in two narrower ways: (1) if `setup-uv`'s cross-run GitHub Actions cache is enabled (N3), `uv` reuses cached built wheels for sdist-only dependencies, which can mask a source-build failure a fresh `pip install` user would hit; (2) `uv`'s PubGrub resolver and build/install behavior differ from `pip`'s, and after #36, `[tray]` is never installed with `pip` in CI or release (`[mcp]` is only installed with `pip` in `publish.yml` at tag time; `rehearse-migration.sh` tests base dependencies only).

---

## 4. Scope and Verification Limits

### What I could not check, and why
- **Live PyPI Trusted Publishing and GitHub Release creation (#38):** Read-only review, and [proof.md](~/.review-runs/2026-12-25-faster-ci/packet/proof.md:7) notes the real PyPI upload and `gh release create` steps were cut off in the dry runs.
- **Repository Actions default `GITHUB_TOKEN` permissions (#36):** Requires GitHub repository settings / API access (read-only local review, no network/GitHub calls).
- **Upstream `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` `action.yml` and CI run logs (#36):** Not in the local checkout, so I could not verify `enable-cache`'s default in `v10.4.2`, whether `0.13.17` is in its bundled checksum table, or whether `setup-uv` downloaded `python-build-standalone` vs reusing `actions/setup-python`.
- **Combined 7-PR macOS run (#35/#36):** [proof.md:6](~/.review-runs/2026-12-25-faster-ci/packet/proof.md:6) notes the final combined branch's Mac job never ran (though each PR's individual CI passed on Linux, Mac, and Windows with unchanged test counts).
- **Other test files outside the desktop job and `test_engine_process.py` (#35):** Kept strictly to the brief's lean file list plus the four desktop test files needed to answer question (b), so I did not audit all remaining ~1,000 tests for other `_ISOLATED_HOME/.anyscribe/` side effects.

### What I inspected
- [brief-r1-neon.md](~/.review-runs/2026-12-25-faster-ci/brief-r1-neon.md)
- [packet/spec.md](~/.review-runs/2026-12-25-faster-ci/packet/spec.md) and [packet/proof.md](~/.review-runs/2026-12-25-faster-ci/packet/proof.md)
- [diffs/pr35-xdist.patch](~/.review-runs/2026-12-25-faster-ci/diffs/pr35-xdist.patch), [diffs/pr36-uv.patch](~/.review-runs/2026-12-25-faster-ci/diffs/pr36-uv.patch), and [diffs/pr38-release.patch](~/.review-runs/2026-12-25-faster-ci/diffs/pr38-release.patch)
- [repo/.github/workflows/publish.yml](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/publish.yml) and [repo/.github/workflows/ci.yml](~/.review-runs/2026-12-25-faster-ci/repo/.github/workflows/ci.yml)
- [repo/tests/conftest.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/conftest.py) and [repo/tests/test_engine_process.py:1-130](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_engine_process.py:1-130)
- Additional files read to settle questions (a) and (b): [repo/pyproject.toml](~/.review-runs/2026-12-25-faster-ci/repo/pyproject.toml), [repo/ui/vite.config.ts](~/.review-runs/2026-12-25-faster-ci/repo/ui/vite.config.ts), [repo/.gitignore](~/.review-runs/2026-12-25-faster-ci/repo/.gitignore), [repo/scripts/rehearse-migration.sh](~/.review-runs/2026-12-25-faster-ci/repo/scripts/rehearse-migration.sh), [repo/tests/test_desktop.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_desktop.py), [repo/tests/test_launcher.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_launcher.py), [repo/tests/test_tray.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_tray.py), and [repo/tests/test_autostart_route.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_autostart_route.py)
~~~~~~

## report-opus-correctness-r1.md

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

## report-fable-fit-r1.md

~~~~~~
FIT REVIEW, round 1: faster CI, PRs #32 to #38

No blockers. Nothing I traced breaks any of the five "must never happen" rules. The open problems are in what the descriptions and the journal tell the owner, not in the code.

## 1. Verdict per PR

- #32 mac-dns: GOOD TO GO. One description line to add (F3).
- #33 npm-audit: CONDITIONAL on rewording its headline number (F2). The code change is fine.
- #34 installer-waits: GOOD TO GO. No findings.
- #35 xdist: CONDITIONAL on F1 (journal claims) and F4 (desktop job flag or its wording).
- #36 uv: GOOD TO GO. One nit (F5).
- #37 split-package: GOOD TO GO, but lowest value. It only pays off after #34, #35 and #36 are in (F6).
- #38 release: CONDITIONAL on being merged by hand, not auto-merged, with the next release watched. No code change needed.

## 2. Findings

**F1, should-fix, CONFIRMED. #35, `docs/building/journal/2026-12-25-faster-ci.md` (tldr, lines 13 to 24, 42 to 48) and the `_index.md` row.**
- The journal describes all seven PRs as done. Its tldr reads "what fixed it" and lists the Mac lookup, the installer sleeps and the npm audit; it also says "On Windows runners, install into a venv" (that is #36) and "with a run under a minute there is little left to save" (true only if everything merges).
- If #35 merges and #32, #33, #34 or #36 do not, the journal states fixes that are not in the repo. The repo's CLAUDE.md says journal entries are never edited afterwards.
- The reverse also fails: if #35 (Medium risk) is the one held back, the other six have no journal entry, which CLAUDE.md requires.
- Smallest fix: merge #35 last among the CI PRs, and before merging reword the entry to say which PRs are in. Or reword now so each item reads as "found, proposed in #NN".

**F2, should-fix, CONFIRMED. #33 description item 1, and the journal's `npm ci | 37 s` row.**
- "Frontend job: 54s -> 21s (61% reduction)" compares November runs with today's run. Today's four runs without the change had frontend jobs of 22, 22, 25 and 30 s, with npm install at 5 to 12 s. #33's own run was 25 s.
- The same step took 2 to 8 s with the audit on in October, on Nov 9 (3 of 4 runs) and on Dec 5 (1 of 2). It was 26 to 47 s on every run from Nov 13 to Nov 21.
- The audit delay comes and goes. On a day like today the PR changes nothing measurable, so the owner would merge a "61%" PR and see no difference.
- Smallest fix: reword to "removes a delay of 0 to 40 s that was present on most November runs; today's unchanged runs were already 22 to 30 s". Fix the journal row the same way.

**F3, should-fix, CONFIRMED. Descriptions of #32, #33 and #36, item 1 and item 2.**
- Each headline is for a job that is not the slowest one: Mac 1m16s, frontend 54s, Windows 1m26s, against the Python job at 1m46s. Merged alone, each leaves the wait for a full run unchanged.
- A product manager reads "46% reduction" as "CI is 46% faster". Those three only matter once #34 and #35 bring the Python job under them.
- Units also differ: #32 to #36 report hours of runner time, #37 and #38 report minutes of waiting, so the seven cannot be ranked against each other.
- No description gives the combined result against his target. From the three combined runs: slowest job 108 s to 37 to 41 s, about 2.6x. A whole uncontended run went from about 110 to 120 s down to 42 to 47 s. That clears 2x and misses 4x.
- Smallest fix: one line in each of #32, #33, #36: "Wait for a whole run: unchanged on its own; needed for the combined 108 s -> about 41 s." State the 2.6x and the 4x miss in the ranking message to him.

**F4, should-fix, PLAUSIBLE. #35, `.github/workflows/ci.yml` desktop job (line 141 on `all-seven`).**
- The desktop job runs `-n auto` without `--dist loadfile`, so tests from one file spread across workers. The description ("keeping each file's tests together and in order") and the journal ("CI uses `--dist loadfile`") say otherwise.
- The three shuffled runs were local. The Windows-only tests in those four files have never run in any order but file order, plus two or three green CI runs. A Windows-only order dependency would show as an occasional red Windows job, which is must-never rule 3.
- Smallest fix: add `--dist loadfile` to that line. One run settles whether Windows keeps its gain (tests 29 s to 15 to 18 s). If it does not, keep the flag as is and correct the two sentences.

**F5, nit, CONFIRMED. #36 description items 1 and 2.**
- Item 1 says the Linux job total "stayed within the noise". The 30-day figure (5.2 to 4.4 hours) only works if the Linux install saving is counted.
- Step timings show the saving is real: install 13 to 25 s with pip, 3 to 6 s with uv including the setup step. Say that instead of "within the noise".

**F6, nit, CONFIRMED. #37 description.**
- It reports "6% as measured". Its real effect is in the combined state: without it the Python job would be about 49 s (32 plus the 17 it moves out), above Windows at about 41 s. So it is worth about 8 s per run, and only after #34, #35 and #36.
- Cost: checks per run go from 9 to 12. In two of the three combined runs a `package` job was the last to finish because it queued 20 to 78 s. Those runs were made during a burst, so this is not proof for normal use.
- Follow-up already noted in the spec: `build` is still installed in the Python job.

**F7, nit, CONFIRMED. #35 journal, last line.**
- "3 of 58 runs since October overlapped". The CI run list shows more than 100 runs since Oct 21. State what the 58 counts, or correct it.

**F8, nit, CONFIRMED. #38, `publish.yml` lines 10 to 11.**
- The only guard against a future check that gates nothing is a comment ("A new check must be added to its `needs`"). Acceptable today; all three check jobs are in `needs`. It belongs in the description's risk line.

## 3. Answers

**a. Do the descriptions meet his three requirements?**
- Form: yes. All seven bodies open with "CI Win" and carry the three numbered items. All are honest that savings are $0 and that the last 30 days had 2 runs.
- Substance: three gaps. #33's number is not attributable (F2). #32, #33 and #36 read as CI speedups but change no wait alone (F3). Nothing states the combined result or the 4x miss (F3).
- The 36-run window checks out: I counted 36 runs from Nov 9 to Nov 21.
- In plain terms for him: all seven together save about 40 minutes of waiting in a busy month, and about 2 minutes in a month like the last one.

**b. Is each PR worth its parts?**
- #32, #34, #35, #36: yes. These four produce almost all of the gain.
- #33: harmless, two words per file. Worth it as insurance against slow-audit days, not as a 61% win.
- #37: marginal, about 8 s of wait once the others are in, for three more check rows. Merge it only if the others go in; skipping it leaves the result at about 2.2x instead of 2.6x.
- #38: the speed gain is about 1 minute per release, 5 minutes in a busy month. Its better argument is not speed: upload and write permissions shrink from every step to the publish job, and the package is built from a clean checkout. Worth merging on that basis, by hand.

**c. Risk ratings.**
- #32 Low, #33 Low, #34 Low, #37 Low: right.
- #35 Medium: right.
- #36 Medium: right, on the low side of Medium. The action pin is real (commit 36300bab is tag v10.4.2 of astral-sh/setup-uv). The repo's default workflow token is read-only, so the new action gets no write access.
- #38 Medium: right, and it is the riskiest of the seven. Every gate is in `needs`, so a failed or skipped check cannot publish. The realistic failure is a release that does not publish, which costs a re-tag.

**d. What I would merge, in order.**
1. #34, then #32: low risk, real gain, no conditions beyond the description line.
2. #36.
3. #33, after rewording.
4. #37.
5. #35 last among the CI PRs, after F1 and F4, so the journal says what is actually merged.
6. #38 by hand, shortly before a release someone watches.
- Candidates for the auto-merge he offered: #32, #34, #33 (reworded), #37. Not #35, #36 or #38.
- I would not refuse any of the seven.

**e. Do #35's docs say only what is true, and hold up if others never merge?**
- No, see F1, F2, F4 and F7.
- The CLAUDE.md line and the `COLUMNS` note are true given #35.
- The journal's Blacksmith and Depot sentence should say "while the repository is under a personal account", which is the actual condition.

**f. Was an obvious bigger win missed?**
- No structural one. In the final combined run the Python job is 27 to 32 s (tests 20 to 24 s, about 8 s of fixed setup) and Windows is 41 s (checkout 6 s, uv setup 6 s, tests 18 s).
- Reaching 4x (27 s) would need the Windows job cut by a third and the slowest test file found and split. No per-test timing is in the packet, so that is the one unexplored lead.
- The two T3-style levers (skipping by path, cancelling superseded runs) are settled as declined and I did not reopen them.
- The platform evaluation he asked for exists only as a journal paragraph inside #35's diff. It belongs in the reply to him.

## 4. What I could not check, and what I inspected

Not checked:
- I ran no tests and no workflows (read-only). The mutation results and shuffled runs in proof.md are taken as claims.
- The real PyPI upload under #38: only a real release can prove it.
- That Blacksmith and Depot refuse personal-account repositories: not looked up. I confirmed only that this repo's owner is a user account, not an organization.
- That T3 Code skips jobs by changed file.
- Mac timings in the final combined configuration: that run's Mac job never got a runner and was cancelled with no steps. I confirmed the only change from the previous combined run was the test distribution mode and docs, so the Mac job was the same as in the two runs that passed.
- Every "after" figure is one or two runs. Today's PR runs took 17 to 27 minutes end to end because Mac jobs queued, so the figures are job durations, not waits.
- Each PR shows one check with no conclusion beside its passing ones (8 passing; 11 on #37). I did not identify it.

Inspected:
- All of packet/, declined.md, the seven descriptions and diffs.
- `ci.yml` and `publish.yml` on `main` and `all-seven`; `rehearse-migration.sh`, `release.sh`, `pyproject.toml`, `.gitignore`, `ui/vite.config.ts`.
- Through gh: head commits and check states of all seven PRs (they match target.md); job and step timings of the three combined runs, the latest run of five branches, and 40 past runs' frontend jobs; the diff between the last two combined commits; the repo's workflow token default and branch protection; the setup-uv tag.

~~~~~~


## report-neon-r2.md

~~~~~~
Verdict: GOOD TO GO' in o and 'Round 1 findings status' in o and 'Delegated task "Neon re-check' in o: best=o[o.index('Verdict: GOOD TO GO'):].strip()+'\n'
    elif isinstance(o,dict): [walk(v) for v in o.values()]
    elif isinstance(o,list): [walk(v) for v in o]
for f in glob.glob(os.path.expanduser('~/.claude/projects/-Users-rish-labs-projects-anyscribe/fae0980b*.jsonl')):
    for l in open(f):
        if 'Neon re-check' in l and 'findings status' in l: walk(json.loads(l))
assert best; open(R+'/report-neon-r2.md','w').write(best); print('r2 report',len(best))
s=open(P+'review-log.md').read()
s=s.replace("| fit (all seven) | claude-fable-5-2 | Agent tool | target.md commits | conditional on wording, F4 | 8 | 7 | 7 |","| fit (all seven) | claude-fable-5-2 | Agent tool | target.md commits | conditional on wording, F4 | 8 | 8 | 7 |")
row="| 2 | correctness (re-check) | Gemini 4 Neon, high | T3 child | ci/release ccc4e96, ci/uv abcf0fd, ci/xdist 4f2b06e | clean | 0 | 0 | 10 | none |\n"
i=s.index("\n| Id | Round |"); s=s[:i]+row+s[i:]
s=s.rstrip('\n')+"""

Exceptions, named: the GPT models were out of quota, so the pass the roster reserves for Astra at size L did not run, and the owner chose the reviewers. #32, #33, #34 and #37 were reviewed only by Claude models, the builder's own family. The Claude reviewers ran with the session's instruction files loaded.
Minutes are approximate for Neon. Opus ran past its 20-minute budget.
Closed after round 2, clean. After the re-check, only this record was added to #35; no reviewer read it. Final combined run 51829308803 and release rehearsal 51829308777: all jobs green, slowest job 39 s.
Pending owner check: the first real release after #38 reaches PyPI.
"""
open(P+'review-log.md','w').write(s)
sp=open(P+'spec.md').read()
if 'limit: ' not in sp: open(P+'spec.md','a').write("""- limit: the cleanup fixture assumes no module-wide fixture seeds `.env` or `config.yaml` in the shared fake HOME (N4).
- limit: two tests assume a runner is not stalled for about 2 s at one instant (O2).
- limit: the "committed output is current" checks do not see a new file that `.gitignore` matches (N1).
""")
E
printf '%s\n' '' '## report-neon-r2.md' '' '~~~~~~' >> $P/findings.md; cat report-neon-r2.md >> $P/findings.md; echo '~~~~~~' >> $P/findings.md
cd $R/fix; git fetch -q origin; git checkout -q ci/xdist; git merge -q --ff-only origin/ci/xdist; D=docs/reviews/2026-12-25-faster-ci; mkdir -p $D; cp $P/*.md $D/; cp $R/brief-r*.md $D/
for f in neon-r1 opus-correctness-r1 fable-fit-r1 neon-r2; do { echo '~~~~~~'; cat $R/report-$f.md; echo '~~~~~~'; } > $D/report-$f.md; done
sed -i '' -E 's#/Users/[a-z]+/#~/#g' $D/*.md
sed -i '' 's/The owner is a product manager and CEO, not a developer: he reads the PR descriptions and decides on them\./The owner reads the PR descriptions, not the code, and decides on them./' $D/brief-r1-fit.md
cat >> docs/reviews/declined.md <<'E'
- 2026-12-25, faster-ci round 1, Gemini 4 Neon (N2), `.github/workflows/ci.yml` @ e289902: "a write-scoped token could reach the new setup-uv action". REFUTED: the repository's default workflow token is read-only (GitHub API, 2026-12-25). The file now sets it to read anyway.
- 2026-12-25, faster-ci round 1, Gemini 4 Neon (N3), setup-uv @ e289902: "uv's cache may be silently on and hide a source-build break". REFUTED: the default is documented and logged, and the package job installs with pip and no cache on every run.
- 2026-12-25, faster-ci round 1, Gemini 4 Neon (N4), `tests/conftest.py` cleanup fixture @ da8430c: "would delete files seeded by a module-wide fixture, and hides tests that leave things behind". Limit: no such fixture exists; the other leftovers were traced and harmless in 22 varied runs.
- 2026-12-25, faster-ci round 1, Gemini 4 Neon (N5), ci.yml @ e289902: "setup-python or setup-uv's python-version is redundant". REFUTED: the logs show uv using setup-python's interpreter, with nothing downloaded twice.
- 2026-12-25, faster-ci round 1, claude-fable-5-2 (F4, in part), ci.yml desktop job @ da8430c: "plain -n auto could make Windows fail at random". REFUTED: 12 shuffled Windows runs passed, and `--dist loadfile` doubled the step.
- 2026-12-25, faster-ci round 1, claude-opus-5-6 (O2), `tests/test_tray.py` lock test and `tests/test_batch_timeout.py` @ da8430c: "thin timing margins on a busy runner". Limit: not reproduced in 40 loops under heavy load; revisit if a runner ever fails on one of them.
E
grep -rnE "/Users/|rishmadaan@|\\\$20|craftedvisions|kraftedx" $D | head; node ~/digos/mycroft/tools/review-log-check.js $PWD/$D; ../probe/.venv/bin/python scripts/check-docs.py | tail -1
git add -A; git diff --cached --stat | tail -20; git commit -qm "Record: independent review of the CI speed-up pull requests

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; git push origin ci/xdist 2>&1 | tail -1
~~~~~~
