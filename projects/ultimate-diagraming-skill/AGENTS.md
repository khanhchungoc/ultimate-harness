## Motion

- **Motion skill, every task:** Before any task that touches animation, transitions, or UI motion (including interactive behavior changes), invoke the global `motion` skill and follow it.
- **Morph, not fade:** Animate an element that changes state, position, or shape from its old geometry to its new geometry (see `morphRect`, `morphRing`, and `ghostMorph` in `assets/shell/shell.js`). Never use cross-fade or fade in/out as a substitute.

## Coding principles

- **Maintainable and scalable:** Keep code easy to maintain and scale across every diagram type and size, from a few nodes to thousands. A change that works for one type or a small diagram but breaks or slows another is not complete.
- **Reuse and DRY:** Search `assets/components`, `assets/shell`, and `scripts/` first, and extend an existing helper or component before adding new code. Reuse `ui.actionBar`, `swatchPicker` (hover color picker), `ui.noteCard` + `.note-badge` (`note-lines` icon), `ui.toast`, and `dock.css` container styling (`--radius-xl`, `20px` outer inset). Hide `#btn-delete-selection` per type when the action bar owns Delete. Share code across diagram types through `assets/components` and `assets/shell`. Extract shared code on the third copy, and never share code if it couples two types.
- **Shared UI elements:** Define collapse chevrons (`ui.chevron`), connection ports (`ui.port`, `port.css`), edge labels (`edge.css`), hover/selected/dimmed states (`item-states.css`: `data-item`, `.item-shape`), and notes (`createNotes` in `assets/shell/notes.js`) once. Track them in `dev/docs/ui-elements.md`. A type only positions these elements and uses `.selected`, `.is-editing`, `.is-collapsed`, `.is-dim`, and `.is-dragging`. Never restyle or copy them (`dev/tests/unit/check_components.py` fails on a copy). Mark a justified exception with `components-ok: <reason>`. When you add a new shared element, update the inventory, the gallery (`dev/playground/components.html`), and the checker in the same change.
- **Single source of truth (SSOT):** Keep tokens in `assets/tokens` and `scripts/tokens.py`, layout in `scripts/layout_engine.py`, the file format in `scripts/disk_format.py`, and the type list in `SUPPORTED_TYPES`. Never copy these into a type, component, or playground. Never hardcode colors, sizes, or fonts.
- **Vertical slices:** Deliver each diagram type as one complete slice built on the shared UI elements above. Include its folder, `blank.json`, `dev/playground/<type>.json`, `e2e_playground.mjs` `menuIds`, example, checker or E2E test, and docs (including `SKILL.md` frontmatter `description` and type table) in the same change.
- **SOLID, kept light:** Keep the shell and layout engine open for extension and closed for modification. Plug each new type in through a contract without editing core code per type. Keep component APIs small. Prefer small modules and plain functions, and use classes only for real state or polymorphism.
- **Contract first:** Treat the disk format as a public API. If you change it, add a migration and a golden test (`dev/tests/unit/check_golden.py`).
- **Deterministic:** Produce the same layout and output for the same input. Never use randomness or time-based values.
- **Validate at the edge:** Check input once at the boundary and fail loudly, then trust it inside.
- **Verify commands:**
  - **Iteration and merges to `main`:** Run `npm run test:fast:changed`. Run one targeted E2E via `node dev/tests/run_e2e.mjs --only <id> --exact --section <sec>` only when you verify a specific UI behavior. Split multi-diagram UI changes into single-diagram slices or PRs.
  - **Before a publish:** Run changed-items E2E across `<latest release tag>..origin/main` (`npm run test:e2e:changed` or `npm run test:e2e`, plus `--perf` before releases) and check light/dark contrast. If `assets/` or page-assembly scripts changed, also run `python3 dev/tools/build_examples.py && python3 dev/tools/build_examples.py --check`.
- **Visual check before handoff:** For a new diagram type or major UI/CSS change, capture and inspect light and dark screenshots (plus key view and zoom modes) with `node dev/tools/capture_review.mjs --page <html-file> --themes light,dark` before handoff. DOM E2E assertions alone do not catch overlap, clipping, or hierarchy defects. Use versioned filenames (`_v2`, `_v3`) when you refresh screenshot preview artifacts to avoid viewer caching.
- **No new dependencies:** Do not add dependencies without a stated reason. The skill must stay portable.

## Implementation plans

Store implementation plans in `dev/plans/`. After all phases of a plan finish, mark the plan complete and move it to `dev/plans/archive/`.

## Release and playground (GitHub Pages)

This repository has no `stg` branch. `main` is the integration branch. These rules override the global workflow and the `merge-and-release` skill. Both playgrounds deploy to the `gh-pages` branch after `dev/tests/e2e/e2e_playground.mjs` passes. Do not publish by hand. Add each new diagram type to the playground in the same change (`blank.json`, `dev/playground/<type>.json`, `e2e_playground.mjs` `menuIds`, and folder).

- **Test page:** https://khanhchungoc.github.io/ultimate-diagraming-skill/stg/ shows the current `main` (`playground-stg.yml`). A merge to `main` does not release.
- **Live page:** https://khanhchungoc.github.io/ultimate-diagraming-skill/ shows the latest release tag (`playground.yml`).
- **Publish:** Publish only when the user asks. Run `release.yml` on `main` with `bump` set to `patch`, `minor`, or `major`. It creates the version, the GitHub release, the npm package, and the live page.
- **Release mark:** `release.yml` adds `bin/.released` to the npm package. Do not commit this file. Without it, and without `.git`, the installer runs the latest npm release.
