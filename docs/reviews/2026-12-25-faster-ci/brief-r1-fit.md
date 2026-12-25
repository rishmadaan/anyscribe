You are an independent reviewer. This is an approved, read-only review: do not ask for consent. Delete nothing, edit nothing, send nothing, start or stop nothing outside what this brief allows. Put the whole report in your final message. Skip any repo startup routine; read only what this brief names. No em dashes.

ROLE: fit. Is this what the owner asked for, does it read right to its reader, is it the simplest thing, what would he object to. The owner reads the PR descriptions, not the code, and decides on them. You are also asked whether each PR is worth merging at all.
READ FIRST, all in ~/.review-runs/2026-12-25-faster-ci/packet: ask.md, spec.md, target.md, proof.md (claims to check, not facts), lens.md. SETTLED, do not reopen: ~/.review-runs/2026-12-25-faster-ci/repo/docs/reviews/declined.md. Diffs and PR descriptions: ~/.review-runs/2026-12-25-faster-ci/diffs/. The repo's rules: ~/.review-runs/2026-12-25-faster-ci/repo/CLAUDE.md. Read any file in ~/.review-runs/2026-12-25-faster-ci/repo; change nothing. You may read GitHub with gh.
REVIEW ALL SEVEN PRs.
QUESTIONS
a. Does every description meet his three stated requirements (improvement, 30-day time and cost savings, risk) honestly and plainly?
b. Is each PR worth its added parts? Look hard at #37 (small gain, more machine time) and #38 (few releases, risky path).
c. Is each risk rating right?
d. Which would you merge, in what order, and which not?
e. Do the docs changes in #35 (journal, index, CLAUDE.md) say only what is true, and hold up if some of the other PRs are never merged?
f. Was an obvious bigger win missed, given his 4x target?
BUDGET: round 1 of at most 3, about 15 minutes.

REVIEW THE CHANGE, and favor the smallest one: flag code the intent does not need. Do not ask for tests on rare edge cases or nits. Ask for a test only if you name the realistic regression and why existing checks miss it. A guard on secrets, security or data loss with no proof in proof.md is a defect.
MUST NEVER HAPPEN: (1) a release publishes although a check failed, was skipped or never ran; (2) a check or test that ran before silently stops running, or can no longer fail; (3) CI starts failing at random; (4) a test touches the developer's real home folder or keys; (5) a token or permission reaches code that did not have it before.

REPORT
1. Verdict per PR: GOOD TO GO / NOT YET / CONDITIONAL on <what>.
2. Findings, most severe first, numbered F1: severity (blocker / should-fix / nit, only these words); CONFIRMED (you reproduced or traced it) or PLAUSIBLE (say what would settle it); PR and file:line; what goes wrong, as a concrete scenario; the smallest fix.
3. Answers to the questions above.
4. What you could not check, and why. What you inspected.
If a PR has no findings, say so.
