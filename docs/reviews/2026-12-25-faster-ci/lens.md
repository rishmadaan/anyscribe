# Lens

The reviewers were given the general and code pull request checklists. In short:

- Is this the job the owner asked for?
- Are claims worded more strongly than their evidence?
- For any check that can say "all fine": name every way it could say so while something is wrong.
- Write the goal as rules, and name any change that breaks one.
- Try to break each fix with concrete inputs. Look for tests that cannot fail.
- Does the same pattern exist elsewhere?
- Races, and state left behind.
- Security: which secrets and permissions can each step reach?
- Docs that claim more than the code does.
- A merge verdict depends on CI for that exact commit.
