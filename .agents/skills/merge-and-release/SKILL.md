---
name: merge-and-release
description: "Merges a finished feature branch, or releases stg to main with the correct version. Use after the user confirms a merge, a pull request, or a release."
---

# Merge and Release

Deliver confirmed work to the correct branch with its full history.

## Inputs

- The user's confirmation for this merge or release. If it is missing, stop and ask.
- The integration branch: `origin/stg` if it exists, otherwise `origin/main`.

## Merge a feature branch

1. Fetch the integration branch and merge it into the feature branch. Resolve merge conflicts.
2. If the target is `main`, complete the "Before a merge to `main`" test stage in `AGENTS.md` on the combined code. Run independent checks in parallel.
3. Test GitHub access with `gh api repos/{owner}/{repo}`. Do not use `gh auth status`, because it can report a valid cloud token as invalid.
4. If the read works, do these steps:
   - Push the branch and open a PR to the integration branch.
   - Wait until the PR checks pass.
   - Fetch the integration branch again. If it has new code, combine it and repeat step 2. If only version numbers changed, continue.
   - Merge with `gh pr merge <pr> --merge`. Omit `--delete-branch` on single-branch clones to avoid local checkout failures.
   - If `gh pr` is blocked, use `gh api` to create the PR (`POST repos/{owner}/{repo}/pulls`) and to merge it (`PUT repos/{owner}/{repo}/pulls/{number}/merge` with `merge_method=merge`).
5. If the read fails, do these steps:
   - Fetch the latest integration branch.
   - Merge the feature branch with `git merge --no-ff`.
   - Resolve merge conflicts, verify the result, and push to the remote target branch.
   - If branch protection rejects the push, push the feature branch and share the GitHub PR link.

## Release `stg` to `main`

1. Review all commits in `origin/main..origin/stg`.
2. Select the version bump: `major` for breaking changes, `minor` for new non-breaking features, or `patch` for fixes, polish, or docs.
3. Give the user the summary and the recommended bump. Wait for confirmation.
4. If the bump is higher than `patch`, apply the `release:major` or `release:minor` label. If the label is missing, create it with `gh`.
5. If the repository has no auto-release workflow or `gh` is unavailable, bump the version in a commit.
6. Merge with a regular merge commit. Never squash-merge, so that the shared history stays intact.

## Limits

- Keep draft implementation plans local or on a branch, unless the user asks to merge them separately.

## Deliverable

Report the PR link, the merged commit, the version if it changed, and the checks that you ran or skipped.
