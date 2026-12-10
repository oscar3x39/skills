# Diff checklist per service

Run per service, with `FROM` = current deployed tag and `TO` = target tag.
Commands use git as an illustration; any version control with a range diff works.

## Ancestry and size

```bash
git merge-base --is-ancestor "$FROM" "$TO" && echo linear || echo DIVERGED
git diff --name-status "$FROM..$TO" -- '<migrations dir>'   # count A and M
```

A diverged range means the target does not contain everything that runs now.
Stop and find out what production has that the target lacks.

## Migrations

- **Added**: a new table is cheap. A new index, column, constraint or foreign
  key on an existing table may lock it; get the row count from the largest
  real environment (catalog estimates are fine, do not scan).
- **Enum changes**: appending a value at the end is often an in-place change;
  inserting or reordering rebuilds the table.
- **Modified old migrations**: read the diff before judging. Compatibility
  fixes and comments are harmless because the migration already ran. A change
  to what an already-run migration does to data is a red flag.
- Write the expected duration next to each risky migration.

## Data and seed scripts

New scripts that must run as part of the release: are they idempotent, do they
have a dry run, can they be reverted? A one-shot data fix has no second try.

## Dependencies

If the lock file changed, the deploy must run the install step. Check that the
deploy procedure for this service actually does; many deploys only check out
code and run migrations. If a dependency comes from a private source, the new
environment needs access to it.

## Config and environment keys

1. List keys the target code reads that the current code does not, from the
   code diff, not from the example file.
2. For each, read its default in code:
   - Has a default: safe to leave unset, unless it backs this release's main
     feature (then it is required; a default means the feature is off).
   - No default and only read behind a disabled flag: safe until enabled.
   - No default and read at boot or on the main path: required.
3. Keys the code reads that the example file lacks: the example drifted; flag them.
4. **Reverse diff**: keys in the running config that the config applied after
   the deploy will not have. Highest risk when config is rebuilt (new
   container, new host, platform upgrade). Each lost key is a feature flag
   (feature stops) or a connection (sync stops). Restore them from the
   pre-upgrade config before the window.

## Runtime version

Compare the declared language and framework versions at `FROM` and `TO`. A
higher major is a platform change: the image is swapped first on every host,
then code, install and migrations run inside the new runtime. The routine
deploy script that installs inside the old runtime will fail.

## Server state before and after

- Before: list local modifications and untracked files per service. Tracked
  modifications stop the deploy until classified. Untracked files the target
  does not add are noted and kept. Untracked files the target adds stop the deploy.
- Compare the worker configs that will be applied with those running now.
  A worker that starts for the first time may drain an old queue; check queue
  depth and decide to purge or hold it. A worker that disappears must be unused.
- After: maintenance mode off, workers and replicas match the baseline, error
  rate on changed endpoints normal.
