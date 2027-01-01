# Review log: release gaps (#41)

Size: M
Sized because: a code PR one revert undoes; it changes no step of the publishing workflow itself, only a test, CI and the guide.
Cap: 2
Packet: v1
Diff r1:  4 files changed, 46 insertions(+), 10 deletions(-)
Diff r2:  4 files changed, 53 insertions(+), 10 deletions(-)

| Round | Role | Model, effort | Lane | Target (sha/version) | Verdict | Raised | Upheld | Minutes | Fixer |
|---|---|---|---|---|---|---|---|---|---|
| 1 | correctness | claude-opus-5-6, high | Agent tool | 36e9aa6 | conditional on A1 | 3 | 3 | 4 | lead |
| 1 | fit | claude-opus-5-6, high | Agent tool | 36e9aa6 | conditional on B1, B2 | 5 | 5 | 4 | lead |
| 2 | correctness (re-check) | claude-opus-5-6, high | Agent tool | 3eaaa25 | good to go | 1 | 1 | 2 | none |

| Id | Round | Reviewer | Severity | Lead verdict | Evidence | Also raised by |
|---|---|---|---|---|---|---|
| A1 | 1 | Opus | should-fix | UPHELD | publish.yml sends two files; no case covered one missing, or a red "Build package" | B2 |
| A2 | 1 | Opus | nit | UPHELD | continue-on-error passed the test; now it fails | |
| A3 | 1 | Opus | nit | UPHELD | Leftover folder; rm -rf first | B4 |
| B1 | 1 | Opus (fit) | should-fix | UPHELD | pypi-guide.md, the 400 row | |
| B3 | 1 | Opus (fit) | nit | UPHELD | The workflow uses no token | |
| B5 | 1 | Opus (fit) | nit | UPHELD | Title reworded | |
| N1 | 2 | Opus | nit | UPHELD | limit: an upload moved to its own job that waits for nothing, yet is listed in needs, passes the test | |

Exceptions, named: Codex was out of credits, so both roles and the re-check were fresh Opus reviewers, the builder's own family. They ran with the session's instruction files loaded.
Closed after round 2, clean. Only this record was added after it.
