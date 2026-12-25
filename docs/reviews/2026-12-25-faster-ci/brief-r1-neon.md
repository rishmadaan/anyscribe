You are an independent reviewer. This is an approved, read-only review: do not ask for consent. Delete nothing, edit nothing, send nothing, start or stop nothing outside what this brief allows. Put the whole report in your final message. Skip any repo startup routine; read only what this brief names. No em dashes.

ROLE: correctness, on three pull requests only. Keep it lean: read the files named here and nothing else unless a finding needs it. Run no tests, start no other agents.
CONTEXT: a Python CLI on GitHub Actions; public repository; the owner wants CI faster without losing any check. #35 runs tests in parallel, #36 installs with uv, #38 splits the release workflow.
READ, in ~/.review-runs/2026-12-25-faster-ci: packet/spec.md, packet/proof.md, diffs/pr35-xdist.patch, diffs/pr36-uv.patch, diffs/pr38-release.patch. Then, in ~/.review-runs/2026-12-25-faster-ci/repo (branch all-seven checked out): .github/workflows/publish.yml, .github/workflows/ci.yml, tests/conftest.py, and tests/test_engine_process.py lines 1 to 130.
QUESTIONS
a. #38: name any way `publish` could run when python, frontend or migration failed, was cancelled or was skipped, including a re-run of only some jobs. Did the split change what gets built and uploaded compared with the old single job (for example the web bundle that ends up in the package)? Are the permissions right for PyPI trusted publishing and for creating the GitHub release?
b. #35: can the cleanup fixture in tests/conftest.py break or hide anything? Does `--dist loadfile` really keep test_engine_process.py's order guarantee? The desktop job uses plain `-n auto`: is that safe?
c. #36: supply-chain risk of the pinned action and pinned uv version; can the uv cache be poisoned from a pull request, or serve stale packages that hide a break pip users would hit?
BUDGET: about 10 minutes.

REVIEW THE CHANGE, and favor the smallest one: flag code the intent does not need. Do not ask for tests on rare edge cases or nits. Ask for a test only if you name the realistic regression and why existing checks miss it. A guard on secrets, security or data loss with no proof in proof.md is a defect.
MUST NEVER HAPPEN: (1) a release publishes although a check failed, was skipped or never ran; (2) a check or test that ran before silently stops running, or can no longer fail; (3) CI starts failing at random; (4) a test touches the developer's real home folder or keys; (5) a token or permission reaches code that did not have it before.

REPORT
1. Verdict per PR: GOOD TO GO / NOT YET / CONDITIONAL on <what>.
2. Findings, most severe first, numbered N1: severity (blocker / should-fix / nit, only these words); CONFIRMED (you reproduced or traced it) or PLAUSIBLE (say what would settle it); PR and file:line; what goes wrong, as a concrete scenario; the smallest fix.
3. Answers to the questions above.
4. What you could not check, and why. What you inspected.
If a PR has no findings, say so.
