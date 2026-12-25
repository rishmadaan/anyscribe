# Review log: faster CI, seven PRs

Size: L
Sized because: #38 changes the workflow that publishes to PyPI, and a bad release cannot be undone by one revert; the other six are CI and test changes reviewed in the same packet.
Cap: 3
Packet: v1
Diff r1:  8 files changed, 229 insertions(+), 70 deletions(-)
Diff r2:  8 files changed, 262 insertions(+), 73 deletions(-)

| Round | Role | Model, effort | Lane | Target (sha/version) | Verdict | Raised | Upheld | Minutes | Fixer |
|---|---|---|---|---|---|---|---|---|---|
| 1 | correctness (#35, #36, #38) | Gemini 4 Neon, high | T3 child | target.md commits | conditional on N1, N2, N3 | 6 | 2 | 10 | claude-opus-5-6 |
| 1 | correctness (all seven) | claude-opus-5-6 | Agent tool | target.md commits | good to go | 3 | 3 | 30 | claude-opus-5-6 |
| 1 | fit (all seven) | claude-fable-5-2 | Agent tool | target.md commits | conditional on wording, F4 | 8 | 8 | 7 | lead (PR text), claude-opus-5-6 |
| 2 | correctness (re-check) | Gemini 4 Neon, high | T3 child | ci/release ccc4e96, ci/uv abcf0fd, ci/xdist 4f2b06e | clean | 0 | 0 | 10 | none |
| 3 | fit and correctness, final go or no-go | claude-fable-5-2, xhigh | Agent tool | all seven at their merge commits | go | 4 | 4 | 18 | lead |
| 3 | correctness, final go or no-go | claude-opus-5-6, xhigh | Agent tool | all seven at their merge commits | go | 3 | 3 | 10 | none |

| Id | Round | Reviewer | Severity | Lead verdict | Evidence | Also raised by |
|---|---|---|---|---|---|---|
| N1 | 1 | Neon | should-fix | UPHELD | Reproduced: git diff --exit-code exits 0 with a new untracked file in web/static | |
| N2 | 1 | Neon | nit (from should-fix) | REFUTED | gh api: default_workflow_permissions is read, so no write token reaches the action; hardened anyway | F, O (both confirm read-only) |
| N3 | 1 | Neon | nit (from should-fix) | REFUTED | The default "auto" is documented and logged as on; the package job's rehearsal installs with pip and no cache on every run | |
| N4 | 1 | Neon | nit | INCONCLUSIVE | limit: a future module-wide fixture that seeds .env or config.yaml; none exists. Other leftovers traced by Opus and harmless in 22 varied runs | O (leftovers) |
| N5 | 1 | Neon | nit | REFUTED | Run log: the venv uses setup-python's interpreter; nothing is downloaded twice | |
| N6 | 1 | Neon | nit | UPHELD | Read | |
| O1 | 1 | Opus | nit | UPHELD | Recomputed | F5 |
| O2 | 1 | Opus | nit | UPHELD | limit: a runner stalled for about 2 s at one instant; not reproduced in 40 loops at load 45 to 60 | |
| O3 | 1 | Opus | nit | UPHELD | Recomputed | F6 |
| F1 | 1 | Fable | should-fix | UPHELD | Read | |
| F2 | 1 | Fable | should-fix | UPHELD | In part: the delay is intermittent, but today's first runs without the change took 31 to 51 s, not 5 to 12; only repeat runs were fast | |
| F3 | 1 | Fable | should-fix | UPHELD | Read | |
| F4 | 1 | Fable | should-fix | UPHELD | The wording half: PR text and journal now say the desktop job splits files. The flake half is refuted: 12 shuffled Windows runs passed (run 51828771523), and loadfile doubles the step (14 s to 29 s) | |
| F5 | 1 | Fable | nit | UPHELD | Step timings | O1 |
| F6 | 1 | Fable | nit | UPHELD | Recomputed | O3 |
| F7 | 1 | Fable | nit | UPHELD | The 58 are pull request runs; the entry did not say so | |
| F8 | 1 | Fable | nit | UPHELD | Goes in #38's risk line | |
| G1 | 3 | Fable | should-fix | UPHELD | whats-automated.md described the old release order; fixed in the follow-up pull request | |
| G2 | 3 | Fable | nit | UPHELD | limit: a break that only pip meets, in the extras, shows at release and blocks it | |
| G3 | 3 | Fable | nit | UPHELD | `build` was unused in the python job; removed in the follow-up pull request | |
| G4 | 3 | Fable | nit | UPHELD | This record said round 2 closed it; round 3 added | |
| X1 | 3 | Opus | nit | UPHELD | limit: a new file that .gitignore matches, as before | N1's limit |
| X2 | 3 | Opus | nit | UPHELD | #39 needs one line resolved in `_index.md`, as its own description says | |
| X3 | 3 | Opus | nit | UPHELD | On `main` before: `test_render_icons_real_icns` needs the `tray` extra on a Mac | |

Exceptions, named: no GPT model was available, so the pass the roster reserves for Astra at size L did not run, and the owner chose the reviewers. #32, #33, #34 and #37 were reviewed only by Claude models, the builder's own family. The Claude reviewers ran with the session's instruction files loaded.
Minutes are approximate for Neon. Opus ran past its 20-minute budget.
Round 2 was clean. Round 3 was the owner's request: a final yes from both Claude reviewers at extra-high effort before merging. Both said go on all seven, and `main` after the merges (76fb48e) has the same tree they read. After the re-check, only this record was added to #35; no reviewer read it. Final combined run 51829308803 and release rehearsal 51829308777: all jobs green, slowest job 39 s.
Pending owner check: the first real release after #38 reaches PyPI.
