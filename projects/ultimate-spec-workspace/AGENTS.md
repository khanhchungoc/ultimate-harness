# Ultimate Spec Explorer (Spec Browser) - Project Harness Rules

## Architecture boundaries

- **One UI core and two thin adapters:** Keep `packages/ui-core` as pure HTML, CSS, and TypeScript. Never access the filesystem or Git directly inside `packages/ui-core`. Route all file I/O, settings, and Git operations through `StorageAdapter` (`packages/ui-core/src/adapter.ts`) so both `packages/ide-ext` (VS Code webview) and `packages/web` (browser File System Access API) stay compatible.
- **Clean Git diffs on Markdown edits:** Keep the read-first view with surgical line-range splices for edits (`+0/-0` no-op diff on untouched lines). Never introduce full-document Markdown re-serialization that reformats untouched lines, comments, alerts, or links.
- **No browser URL state in VS Code webviews:** Do not assume a browser URL bar exists. Store view and user preferences through `getSettings` / `saveSettings`, VS Code webview state, or IndexedDB (`packages/web`).

## Skill routing overrides

- **Skip `ui-styling`:** Spec Browser uses vanilla TypeScript and plain CSS with CSS variables (zero React, Tailwind, or shadcn/ui). Use `engineering-standards` and `modern-web-guidance` for UI work. Use `motion` when you touch animations or transitions, and use `unslop` for UI polish.
- **Reuse existing CSS tokens:** Use tokens from `packages/ui-core/src/styles/ultimate-tokens.css` and `packages/ui-core/src/styles/spec-browser.css` (plus VS Code theme variables) instead of hardcoding colors, fonts, or spacing.

## Security guardrails

- **Sanitize rendered content:** Sanitize untrusted HTML and SVG rendered from Markdown, diagrams, emails, or document previews with `dompurify` at the render sink.
- **Preserve webview and iframe isolation:** Keep VS Code webview Content Security Policy (`nonce`, `localResourceRoots`), sandboxed diagram iframe permissions, and `postMessage` message validation intact (`packages/ide-ext/src/webviewPost.ts`, `packages/ide-ext/src/chatBridge.ts`).
- **Enforce workspace path bounds:** Validate file paths in `packages/ide-ext` file operations so moves, renames, reads, and writes cannot escape the open workspace.

## Testing and verification

- **During iteration:** Run `npm run test:changed` (executes `scripts/run-scoped-tests.mjs` for scoped unit and Playwright E2E tests). For pure logic changes, run the relevant workspace test command (`npm test --workspace=packages/ui-core`, `packages/ide-ext`, or `packages/web`).
- **Before PR or merge to `main`:** Run `npm test`, `npm run build`, and `npm run test:e2e` (or confirm CI `PR Scoped Tests` covers the touched slices).
- **Bundled diagram sync:** If you update `ultimate-diagram`, run `npm run sync:ultimate-diagram` to refresh the synced diagram assets and tokens.

## Branching and release (GitHub Actions)

- **Single integration branch (`main`):** This repository has no `stg` branch. Branch feature worktrees from `origin/main` and open PRs against `main`.
- **Automatic VSIX and web release:** Merging to `main` triggers `.github/workflows/package-vsix.yml`, which runs all tests and E2E, deploys `packages/web/dist` to GitHub Pages, bumps the patch version across all workspaces, and builds the `.vsix` artifact. Publishing a GitHub Release tag (`1.2.3` or `v1.2.3`) overrides the packaged version to match the tag.
