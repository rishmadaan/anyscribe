## Every review

- Is this the job he asked for? (The Workflows page took two review rounds
  before he re-scoped it.)
- Use it the way he will: the shipped build, installed, on his device, by his
  path, with no test hooks. Which copy does his device actually load? (Readwell
  v1 and Lantern both passed review and failed in his hands.)
- A stranger install test starts where a new user starts: a fresh HOME, a PATH
  without the tool's install folder, and no git identity; adding the install
  folder to PATH for the tester hides the first thing a newcomer hits.
  (2026-11-25: Forge's quick start promised a PATH warning the installer never
  printed; the stranger test missed it because its brief put the install
  folder on PATH.)
- Claims worded stronger than their evidence.
- A list, check or report that can say "nothing" or "all fine": name every way
  it could say so while something is there (not read, filtered out, closed, no
  date, in a reply), and whether each is shown or stated as a limit.

## Code PR

- His goal written as invariants; name any change that breaks one.
- Try to break each fix with concrete inputs: <list them>.
- Tests that cannot fail (a check that passes with its guard removed), N/A
  entries hiding checks that could run, a test environment unlike the real one
  (same host for fixture and server, test-only permissions, other screen widths).
- Fixture tests must set test-owned home folders and ports in their shared defaults,
  so no case silently uses real or inherited endpoints.
- A feature that sits on someone else's page (Gmail, Notion, a news site): list
  the ways a person reaches each state (already open, opened by hand, closed and
  reopened, arrived by a link) and check the real page in each one. A page
  looked at in one state proves only that state. (2026-12-25: Readwell's Gmail
  button passed three review rounds and a look at real Gmail, and was missing on
  every message opened by hand.)
- A fix for something the owner saw: is it proven on his exact case (the same
  page, setting and steps), with the old version showing what he saw? If only a
  similar case was tried, say so and name what else could cause it.
- The same pattern elsewhere: "any other <thing> with the same <bug> pattern?"
- Races, aborts, state left behind (timers, holds, pending taps, history entries).
- A fix that infers a fact from message timing or call order: is the fact itself
  available (the part that owns the state, the item's own text or id, the tool's
  own cleanup)? Inference is the usual root of fixes that keep failing
  (2026-11-30, Readwell follow-ups).
- Security boundary: <origin, path traversal, encoded paths, redirects, secrets
  reachable from which branch>.
- A filter that decides what leaves the machine: try a misspelt, renamed, blank
  and unreadable setting. Each must stop it, and its guard must check contents,
  not repeat the filter's own test. (2026-12-24, Tulsi's GitHub copy)
- Docs and spec that claim more than the code does; spec that was wrong and got
  built anyway.
- CI on this exact SHA; a merge verdict is conditional on it.
- A memory of past answers in front of a check: let a full read find a problem,
  then run the ordinary check again; it must still report it. Also rename a
  folder, and remove a record the index expects. (2026-12-25: a damaged chat
  found by `--full` read as fine an hour later; one note with no vector emptied
  a search with no error.)

