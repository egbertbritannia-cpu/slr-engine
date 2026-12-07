# Git and Workspace Safety Rules (`slr-engine`)

> Priority: **MANDATORY** for all agents and subagents operating in this workspace.

## 1. No Automatic Git Commits or Pushes

- **NEVER run `git commit`** automatically after editing files, fixing bugs, or refactoring. Leave all verified changes unstaged/uncommitted in the working tree for user review unless the user explicitly instructs a commit in plain text.
- **NEVER run `git push`** (including `--force` or `--force-with-lease`). Pushing to remote repositories is strictly user-initiated.
- **NEVER run destructive Git commands** (`git reset --hard`, `git clean -fd`, `git checkout -- .`, `git add .`) that could overwrite user files or accidentally stage untracked directories.

## 2. Protect User Research Data & Historical Evidence

- **Isolate `SLR_ENGINE_DATA`**: Never launch `src/slr_engine/ui/app.py`, `src/slr_engine/core/worker.py`, or ad-hoc scripts against `%USERPROFILE%\SLR-Engine`. Always point temporary workspaces to a unique subdirectory inside `tmp/`.
- **Preserve Frozen Evidence**: Never edit, delete, or overwrite files in `dist/`, `artifacts/test-runs/20261205/`, `references/coursework/`, or `tests/fixtures/slr/compatibility/ai17-workspace.zip`.
- **Preserve `.pytest_cache` & Worktrees**: Do not alter ACLs on `.pytest_cache` (always pass `-p no:cacheprovider`) and do not touch `.venv/worktrees/`.

## 3. Required Handoff Report After Any Edit

After finishing code or configuration changes:
1. Run the relevant verification commands (see `.agents/skills/slr-dev-verify/SKILL.md`).
2. Run `git status --short` and `git diff --stat` to report exact modified and untracked files.
3. Stop without committing so the user can review diffs and commit manually.
