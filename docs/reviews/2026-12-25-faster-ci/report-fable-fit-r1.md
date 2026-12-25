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
