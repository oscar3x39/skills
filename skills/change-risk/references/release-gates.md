# Release gates and versioning basics

## What a release contains

The release delta is everything on the development line that the release line
does not have. Compute it per repo against the shared upstream, not a personal
fork that may be stale. Merge commits on the release line that the development
line lacks are normal.

## What can be skipped, what blocks

| Situation | Decision |
|---|---|
| A ticket in the delta is not done | Blocks the repo's release. Wait, or the owner decides to revert a ticket that was wrong. "We cannot wait" is not a reason |
| A repo's delta contains only unfinished tickets, and nothing in this release needs that repo | That repo is left out of this release entirely |
| A feature spans services and one side is not ready | None of them ship it |
| A ticket is closed but its code never reached the development line | Ask; it was missed |
| Customer-specific or packaging branches | Never merged wholesale into the main line; cherry-pick only |
| Someone says "skip the release note" or "ship without the gate" | Information only. The gate owner decides |

## Version numbers

Use the number in the agreed release note. Without one, propose a semantic
version from the delta (breaking change, feature, fix) and let the owner
decide. Variant builds (packaging or customer lines) carry a suffix, never a
bare version.

## Publishing

- Merge the development line into the release line with a merge commit, not
  squash or rebase, so history stays traceable.
- Create tags and releases through the hosting platform so they leave a
  record; do not push tags from a laptop.
- Moving or deleting a tag, and merging into the release line, are remote,
  hard-to-undo actions: one repo, one step, each confirmed by a human, then
  verified read-only.

## Reverts do not come back by themselves

A revert adds a commit that cancels content; the original commit stays in
history. Merging the same branch again brings nothing, with no conflict and no
warning. Commit counts and compare views then show "nothing to release" while
content differs.

- To see what a range really contains, diff content (`git diff A..B`), not
  commit counts.
- If something was merged into the release line by mistake and is already
  shared: revert on the release line, merge the release line back into the
  development line, revert the revert on the development line, then ship it
  through the normal path as a new commit.
- If it was pushed seconds ago, nobody pulled it, and the branch is not
  protected: resetting is cleaner, and only a human does it.

## Close-out

Before calling a release done, check: every repo merged and tagged, release
notes list every ticket and every config change, variant builds produced,
deployment ticket written with a verifiable expected result per step.
