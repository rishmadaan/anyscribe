# Review log: all open pull requests (#32 to #39)

Size: L
Sized because: #38 changes the workflow that publishes to PyPI, and a bad release cannot be undone by one revert; #39 and the rest are test and CI changes.
Cap: 3
Packet: v1
Diff r1:  37 files changed, 431 insertions(+), 486 deletions(-)
Diff r2:  31 files changed, 173 insertions(+), 388 deletions(-)

| Round | Role | Model, effort | Lane | Target (sha/version) | Verdict | Raised | Upheld | Minutes | Fixer |
|---|---|---|---|---|---|---|---|---|---|
| 1 | correctness (#39) | claude-opus-5-6, xhigh | Agent tool | 14a90cc94 | merge after fixes | 7 | 7 | 33 | lead |
| 1 | fit (#39) | claude-fable-5-2, xhigh | Agent tool | 14a90cc94 | merge after fixes | 10 | 9 | 15 | lead |
| 1 | correctness (#32 to #38, all eight) | claude-opus-5-6, xhigh | Agent tool | target.md commits | merge all seven; #39 after update | 3 | 3 | 20 | lead |
| 1 | correctness and fit (#38, merge plan) | claude-fable-5-2, xhigh | Agent tool | target.md commits | merge | 4 | 4 | 12 | none |
| 2 | correctness (re-check of #39) | claude-opus-5-6, xhigh | Agent tool | ead7822 | merge | 2 | 2 | 15 | lead |

| Id | Round | Reviewer | Severity | Lead verdict | Evidence | Also raised by |
|---|---|---|---|---|---|---|
| A1 | 1 | Opus | blocker | UPHELD | #39 conflicted with main after #32 to #38 and #40 were merged | B1, C2 |
| A2 | 1 | Opus | should-fix | UPHELD | Break stop-posts: old suite fails, new passed | |
| A3 | 1 | Opus | should-fix | UPHELD | Break sh-password; the lead had overruled the judging agent | |
| A4 | 1 | Opus | should-fix | UPHELD | Read: the index said nothing was lost | |
| A5 | 1 | Opus | should-fix | UPHELD | Breaks needslogin, ram-mix, ram-euro | |
| A6 | 1 | Opus | should-fix | UPHELD | main runs take 45 to 54 s since the merges | B2, C2 |
| A7 | 1 | Opus | nit | UPHELD | Breaks first-launch-keys, jobs-404-empty; liveTray hang forced | |
| B3 | 1 | Fable | should-fix | UPHELD | Counted: most cuts are duplicates, and the text did not lead with that | |
| B4 | 1 | Fable | should-fix | UPHELD | No workflow runs node --test | |
| B5 | 1 | Fable | should-fix | UPHELD | Read | |
| B6 | 1 | Fable | nit | UPHELD in part | Two tests cut. The third was the only check that instagram.browser defaults to empty (break browser-default), so it stayed | |
| B7 | 1 | Fable | nit | UPHELD | List now dated | |
| B8 | 1 | Fable | nit | UPHELD | Moot: CI timing left the text | |
| B9 | 1 | Fable | nit | UPHELD | Temp folder named in the text | |
| B10 | 1 | Fable | nit | REFUTED | mine.py has no cap: 170 events, 100 after removing those already seen elsewhere | |
| C1 | 1 | Opus | should-fix | UPHELD | On main, from #36: no CI step installs [tray] with pip. Follow-up, not #39 | |
| C3 | 1 | Opus | nit | UPHELD | limit: moot, all merged | |
| D1 | 1 | Fable | should-fix | UPHELD | On main, from #38: only a comment says a new release check must be listed in needs. Follow-up | |
| D2 | 1 | Fable | should-fix | UPHELD | On main, older: the checklist's manual upload skips the failed check. Follow-up | |
| D3 | 1 | Fable | nit | UPHELD | limit: known, N1 of the earlier review | |
| D4 | 1 | Fable | nit | UPHELD | limit: the trade-off in C1 | C1 |
| E1 | 2 | Opus | nit | UPHELD | Wording only: a renamed JSON route does fail such a test | |
| E2 | 2 | Opus | nit | UPHELD | Wording only: six checks, not four | |

Exceptions, named: no GPT or Gemini model was available, and the owner chose Claude reviewers, so every reviewer shares the builder's family. They ran with the session's instruction files loaded.
#32 to #38 were merged by another session while round 1 was running, after that session's own final review. Both round 1 reviewers of those seven said merge.
Closed after round 2, clean. E1 and E2 are wording fixes made after it and read by no reviewer.
Follow-ups on main, not part of #39: C1, D1, D2.
