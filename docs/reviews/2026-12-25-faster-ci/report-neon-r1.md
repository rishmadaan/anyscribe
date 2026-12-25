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
- Additional files read to settle questions (a) and (b): [repo/pyproject.toml](~/.review-runs/2026-12-25-faster-ci/repo/pyproject.toml), [repo/ui/vite.config.ts](~/.review-runs/2026-12-25-faster-ci/repo/ui/vite.config.ts), [repo/.gitignore](~/.review-runs/2026-12-25-faster-ci/repo/.gitignore), [repo/scripts/rehearse-migration.sh](~/.review-runs/2026-12-25-faster-ci/repo/scripts/rehearse-migration.sh), [repo/tests/test_desktop.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_desktop.py), [repo/tests/test_launcher.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_launcher.py), [repo/tests/test_tray.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_tray.py), and [repo/tests/test_autostart_route.py](~/.review-runs/2026-12-25-faster-ci/repo/tests/test_autostart_route.py)~~~~~~
