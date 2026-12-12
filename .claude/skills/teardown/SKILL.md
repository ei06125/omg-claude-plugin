---
name: teardown
description: Terminates session, saving important info to long-term and medium-term memory. Only runs when invoked as /omg:teardown.
argument-hint: "[session-name]"
disable-model-invocation: true
---

Terminates session, saving important info to long-term and medium-term memory.

## Terminate Session

Before writing in a Git worktree, check both the index and working tree for each destination, including
untracked files. Skip any destination with pre-existing staged, unstaged, or untracked changes. Leave
those files untouched and report the skipped paths.

- For all scripts created, save them into a scripts/ dir within its corresponding working dir.
- Omit credentials, secrets, private paths, personal data, and production or customer data from the
  conversation summary and cross-session notes before saving them. Use non-sensitive descriptions
  and leave out details that cannot be safely redacted.
- When `$ARGUMENTS` is given, save the summary in `.claude/session-$ARGUMENTS/`. Treat the full name
  as a single directory component and reject names containing path separators.
- Otherwise, use the most recently modified direct `.claude/session-*/` directory, breaking ties by
  lexicographically greatest directory name. If none exists, create `.claude/session-$DATETIME/`
  using the current UTC time in `YYYYMMDDTHHMMSSZ` format.
- Save the summary also to the DIARY.md within .claude/ dir (create if none).
- Save cross-session information into the DIARY.md as well.
- Save important information unrelated to workspace in long-term memory (~/.claude probably).
- Save user profiling data (e.g. speech style) into `~/.claude/PEDRO.md`. Check that the resolved
  path is outside any Git worktree before writing. Skip the profile if it would land in a worktree.

## Commit

In a Git worktree, consider only changed files written by this teardown. Exclude `PEDRO.md`, Git-ignored
files (including tracked files that match ignore rules), and paths outside the worktree. Skip the commit
if no eligible changes remain.

1. Before staging, inspect the proposed paths and exact content changes, including new files. Check
   scripts as well as summaries and notes for secrets, credentials, private paths, personal data, and
   production or customer data. Redact sensitive content from teardown's changes and review again.
   Stop without committing if any proposed artifact cannot be made safe.
2. Stage only the reviewed files by explicit literal path. Review the staged diff against HEAD for
   those paths, and confirm the working-tree content for them still matches the staged content.
   Stop if the paths or content differ from what was reviewed.
3. Run `git --literal-pathspecs commit --only -m "<message>" -- <reviewed paths>` using the same
   explicit file list. Preserve unrelated staged changes. Create a new commit with hooks enabled,
   never amend, and do not push.
