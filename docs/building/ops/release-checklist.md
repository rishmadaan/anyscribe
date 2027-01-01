---
type: reference
tags: [release, checklist, versioning, pypi, distribution]
tldr: "Step-by-step checklist for every anyscribe release — version bump through PyPI publish and post-release verification."
---

# Release Checklist

Follow this every time you release a new version of anyscribe. Do not skip steps.

---

## Pre-Release

### 1. Make Sure Code Is Ready

```bash
# Run tests
pytest

# Lint
ruff check src tests scripts

# Format
ruff format src tests

# Run the app — smoke test key commands
anyscribe --version
anyscribe doctor
```

Everything must pass. Do not release with failing tests or lint errors.

### 2. Check That All Docs Are Updated

Run through `docs/building/COMMIT_CHECKLIST.md`:

- [ ] README reflects current features and commands
- [ ] `docs/user/commands.md` covers any new/changed commands
- [ ] `docs/user/configuration.md` covers any new config options
- [ ] `docs/user/getting-started.md` is still accurate
- [ ] `docs/user/providers.md` reflects current providers
- [ ] `docs/building/` has a journal entry for significant changes
- [ ] `BACKLOG.md` is updated (move completed items, add new ones)
- [ ] `CHANGELOG.md` has an entry for the version you're about to tag —
      user-facing "what changed for you", not implementation detail. Write it
      **before** running the release script: `scripts/check-docs.py` fails the
      build when the shipped version has no entry.

### 3. Decide the Version Number

SemVer rules for this project:

| Change Type | Bump | Example |
|-------------|------|---------|
| Bug fix, typo, small tweak | PATCH | 0.3.0 → 0.3.1 |
| New feature (backwards compatible) | PATCH for a bounded addition, MINOR only for a milestone | 0.13.2 → 0.13.3 |
| Breaking change (config format, removed commands, renamed flags) | MAJOR | 0.x → 1.0.0 |

> While in `0.x` pre-stable, breaking changes are allowed between minor versions.

---

## Release

### 4. Run the Release Script

The release script bumps version, commits, tags, and pushes — which triggers GitHub Actions to build and publish to PyPI automatically.

```bash
./scripts/release.sh X.Y.Z "Short description of what changed"
```

This does everything in one shot:
1. Updates version in `__init__.py` and `pyproject.toml`
2. Commits the bump
3. Creates git tag `vX.Y.Z`
4. Pushes commit + tag → triggers `.github/workflows/publish.yml` → publishes to PyPI

The workflow also verifies the tag matches the package version before publishing.

> **This is irreversible.** Once published, a version number is permanently claimed on PyPI. If something is wrong, release a new PATCH version.

### Manual Alternative

To tag without the script:

```bash
# Bump version in __init__.py AND pyproject.toml, then:
git add src/anyscribe/__init__.py pyproject.toml
git commit -m "Bump to vX.Y.Z"
git tag vX.Y.Z
git push && git push --tags
```

### If the Publish Workflow Fails

Open the run on GitHub's Actions page and see which job is red.

- **A check failed**: `python`, `frontend` or `migration` is red and `publish` is skipped, or
  `publish` is red at "Verify version matches tag". Nothing was published. **Do not upload by hand:
  that skips the check that failed.** If it was a one-off glitch, press **Re-run failed jobs**. If it
  was real, fix it on `main` and release the next PATCH version.
- **Every check passed and the "Publish to PyPI" step failed.** Look on PyPI first.
  If the version is not there, press **Re-run failed jobs**. Only if that keeps failing, upload by
  hand from a clean copy of the tag:

  ```bash
  git clone --branch vX.Y.Z --depth 1 https://github.com/rishmadaan/anyscribe.git /tmp/anyscribe-release
  cd /tmp/anyscribe-release
  python -m build
  twine check dist/*
  twine upload dist/*
  ```
- **The version is on PyPI but the GitHub Release is missing.** Do not re-run; create the release as
  in step 6.

---

## Post-Release

### 5. Verify the Published Package

```bash
# Install in a clean environment to verify
python -m venv /tmp/anyscribe-test
source /tmp/anyscribe-test/bin/activate
pip install anyscribe
anyscribe --version    # Should show new version
anyscribe doctor       # Should pass
deactivate
rm -rf /tmp/anyscribe-test
```

### 6. Check the GitHub Release

After a successful publish workflow, verify the automatically created GitHub Release and edit its notes if needed. If the workflow failed after the PyPI upload (its Create GitHub Release step), or you published manually with twine, check whether the release exists; create it only when it is missing: `gh release create vX.Y.Z --title vX.Y.Z --generate-notes`.

### 7. Verify Update Path Works

```bash
# From an existing install, test that update works
anyscribe update --check    # Should detect new version
anyscribe update            # Should install it
anyscribe --version         # Should show new version
```

### 8. Write a Building Doc Journal Entry

For significant releases, create `docs/building/journal/YYYY-MM-DD-vXYZ-<slug>.md` describing what changed and why. Update `docs/building/_index.md`.

---

## Quick Reference (Copy-Paste Block)

For when you just need the commands:

```bash
# Pre-flight
pytest && ruff check src tests scripts

# Release (one command does everything)
./scripts/release.sh X.Y.Z "description"

# Verify (after GitHub Actions finishes ~1-2 min)
pip install --upgrade anyscribe
anyscribe --version
```

---

## If Something Goes Wrong

| Scenario | What to Do |
|----------|-----------|
| Uploaded with a bug | Release a PATCH (X.Y.Z+1) immediately |
| Wrong version number | Can't undo — release the correct version as the next bump |
| Upload fails with 403 | API token expired — regenerate at pypi.org, update ~/.pypirc |
| Upload fails with 400 | Version already exists — you need a new version number |
| `anyscribe` command not found after install | Check `[project.scripts]` in pyproject.toml, rebuild; on Windows try `python -m anyscribe --version` |
| Tests pass locally but package broken | Before tagging, build and install the wheel in a clean venv: `rm -rf dist && python -m build && pip install dist/*.whl`; step 5 checks the published copy |
