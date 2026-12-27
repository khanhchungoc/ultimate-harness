# Detective Wifey - Project Harness Rules

## Project Principles

- **No Em Dashes:** Never use em dashes in responses, code, documentation, or UI text. Use a hyphen (`-`) instead.
- **Code Changes Agent:** The agent that writes the code must read and follow [.agents/agents/frontend-game-developer.md](.agents/agents/frontend-game-developer.md) before and during any code change. If you delegate the change, put the absolute path of this file in the brief.
- **Global Harness Assets:** Use global `Ponytail` rules from root `AGENTS.md` and global `ui-ux-pro-max`, `motion`, `ui-styling`, and `engineering-standards` skills from `ultimate-harness`. Do not duplicate them here.
- **Project-Only Assets:** Project-specific agent and skills live in this folder (`.agents/agents/frontend-game-developer.md`, `.agents/skills/develop-virtual-app/`, `.agents/skills/level-designer/`, `.agents/skills/research-project-knowledge/`). Install them to user scope with `python install.py --project detective-wifey`, or link them into the repo with `python install.py --project detective-wifey --target <path-to-detective-wifey>`.

---

## Project Context Reference (in `detective-wifey` repo)

- **Runtime Code Ownership:** `.agent-artifacts/project-knowledge-base/solution-context/architecture/runtime-code-ownership.md`
- **Product:** *Bắt được Tiểu tam* (Jealous Wife Detective Game)
- **Project Summary:** `.agent-artifacts/project-knowledge-base/project-summary.md`
- **Requirements SSOT:** `.agent-artifacts/requirements/output/vision-scope.md`
- **Software Architecture SSOT:** `.agent-artifacts/project-knowledge-base/solution-context/architecture/apps-features-architecture.md`
- **Universal Design System SSOT:** `.agent-artifacts/project-knowledge-base/solution-context/design-system/design.md`
- **Micro-App Design SSOT:** `.agent-artifacts/project-knowledge-base/solution-context/apps/`
- **Story & Level Design SSOT:** `.agent-artifacts/requirements/stories/`

---

## Deployment (GitHub Pages)

This repository has no `stg` branch. `main` is the integration branch. These rules override the global workflow and the `merge-and-release` skill.

`.github/workflows/deploy.yml` publishes one site:

- **Test page:** https://khanhchungoc.github.io/detective-wifey/stg/ shows the current `main`. Each merge to `main` updates it.
- **Live page:** https://khanhchungoc.github.io/detective-wifey/ shows the latest release tag (`vX.Y.Z`). A merge to `main` does not change it.

- **Before a merge to `main`:** Run the fast tests for the touched area. Do not run the full browser suite.
- **Publish:** Publish only when the user asks. Run the workflow on `main` with `publish` set to true and `bump` set to `patch`, `minor`, or `major`. The workflow runs the full browser suite, updates both pages, and creates the tag.
- **Version:** The release tag is the only record of the live version. Do not change the version in `package.json` for a release.
