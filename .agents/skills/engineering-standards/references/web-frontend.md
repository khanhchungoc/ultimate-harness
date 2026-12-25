# Web Frontend Engineering Standards

Load when designing, implementing, reviewing, or refactoring web frontend logic, state management, async flows, accessibility semantics, or browser security.

*Scope note: Visual layout, choice of design tokens, CSS styling, and UI animations belong to dedicated design and motion skills (`ui-ux-pro-max`, `ui-styling`, `design-system`, `design`, `motion`). This reference covers frontend engineering correctness and the reuse of UI parts.*

## State Ownership and Async Race Conditions

- **Keep one owner per piece of state.** Derive computed values during render rather than synchronizing duplicate state with effects. Do not copy props or server responses into local state unless managing an explicit, user-editable draft with a clear reset rule.
- **Guard against stale in-flight responses.** Rapid typing, filter switches, or route changes easily cause an older, slower request to resolve *after* a newer one and overwrite fresh UI. Cancel superseded requests with `AbortController` or ignore responses whose request ID/token no longer matches the latest request.
- **Handle all five data states explicitly.** Every async view must handle `loading`, `empty`, `error` (with recovery/retry), `partial/stale` (background refresh or partial failure), and `success`—never flash an empty-state illustration while data is still loading or leave an infinite spinner on error.
- **Sync navigable state with the URL.** Search filters, active tabs, sort order, and pagination that users expect to bookmark, share, or return to via the browser Back button belong in URL state, not ephemeral component memory.

## Accessibility Semantics (Engineering Layer)

- **Use native interactive elements.** Use `<button type="button|submit">` for actions and `<a href="...">` for navigation. Clickable `<div>` or `<span>` elements break keyboard activation (`Enter`/`Space`), focus order, screen-reader roles, and right-click/open-in-new-tab behavior.
- **Manage keyboard and focus in overlays.** Modals, drawers, popovers, and menus must move focus inside on open, keep Tab focus trapped while modal, close on `Escape`, and restore focus to the triggering element on close.
- **Wire programmatic form labels and errors.** Every input needs an explicit `<label htmlFor>` (or `aria-labelledby`), linked error/hint text via `aria-describedby`, and `aria-invalid` on failure. Never rely on `placeholder` as the only label.
- **Announce dynamic status changes.** Inline validation summaries, toast alerts, and async save/error results must use appropriate `role="alert"` / `aria-live="polite"` regions so assistive tech hears updates without stealing focus.

## Shared UI Parts

- **Search before you build.** Before you add a dialog, menu, popup, icon button, or form row, search for the shared version. Extend it when a feature is missing. Do not build a second one.
- **Share the behavior, not only the style.** Keep position, focus, `Escape`, and outside clicks of overlays in one helper. Copies of this logic drift first.
- **Extract on the third copy.** If two copies exist and you need a third, move the shared part out first.
- **Guard the shared part.** When you add a shared part, list it in the repository's `AGENTS.md` and add a test that fails on a new copy.

## Browser Security

- **Eliminate XSS sinks.** Never pass untrusted strings into `innerHTML`, `outerHTML`, `document.write`, `dangerouslySetInnerHTML`, or unescaped template HTML. If rich HTML rendering is required, sanitize with a vetted library (for example, DOMPurify) right at the render sink.
- **Validate dynamic URLs and redirects.** Reject `javascript:`, `vbscript:`, and unexpected `data:` schemes in user-supplied `href`/`src` attributes. Restrict post-login `next`/`returnTo` redirect targets to relative same-origin paths (blocking `//evil.com` protocol-relative bypasses).
- **Respect auth and CSRF boundaries.** Never rely on client-side checks for authorization, never embed private API keys in frontend bundles, and ensure cookie-authenticated mutations pair with backend CSRF defenses (`SameSite`, CSRF token, or Origin verification). Avoid storing long-lived sensitive tokens in `localStorage` when `HttpOnly` cookies are viable.

## Performance and Lifecycle Resilience

- **Avoid sequential request waterfalls.** Start independent data fetches in parallel (`Promise.all` / route-level loaders) instead of chaining fetch -> render child -> fetch child -> render grandchild.
- **Clean up side effects on unmount and dependency change.** Always tear down `addEventListener`, `setInterval`/`setTimeout`, `ResizeObserver`/`IntersectionObserver`, WebSockets, and store subscriptions to prevent memory leaks and post-unmount state errors.
- **Prevent double submission.** Disable or guard async submit buttons and form handlers while a mutation is in flight, and prevent Enter-key resubmission during processing.
- **Survive real-world content.** Test how components behave with very long unbroken strings (URLs, emails, German/Vietnamese labels), zero items, and hundreds of items—prevent horizontal overflow or clipping of primary buttons.

## Live Browser Verification (UI vs. Headless Split)

- **UI and interactive changes (require live browser verification):** When modifying rendered UI, layout, navigation, focus/keyboard flows, gestures, or client-side persistence/recovery, verify against a running dev server with live browser tooling (such as `chrome-devtools` MCP):
  - **Zero console/runtime errors:** Confirm no uncaught console errors, unhandled promise rejections, or framework/hydration warnings on load and during interaction.
  - **Touch and hit targets:** Audit interactive controls for accessible sizing (`>= 44x44px` on touch/mobile viewports; expand hit areas with padding when visual icons are smaller) and verify no horizontal overflow or clipped primary actions.
  - **Interactive checks:** Exercise the changed flows directly (clicks, form validation, keyboard navigation/Escape/focus restoration, gestures, and reload persistence where applicable) rather than relying solely on static builds or unit tests.
- **Headless and pure-logic changes (skip browser setup):** Pure state reducers, data mappers, schemas, utilities, API clients, and unit/contract tests do not need a dev server or browser target; verify with typechecks and automated tests instead.
- **Unavailable browser tooling:** If live browser verification is required for a UI change and no browser MCP or local dev server can run, run all deterministic checks (typecheck, build, automated tests) and explicitly report live browser checks as unverified.

## Common Real-World Compromises

Raise these trade-offs explicitly before deciding:
- **Optimistic UI vs. wait-for-server:** Optimistic updates feel faster but complicate error rollback and conflict handling; prefer wait-for-server (with clear pending state) for destructive, financial, or server-validated mutations unless instant feedback is critical.
- **URL query state vs. local state for complex filters:** Putting deep nested filter builders in the URL can hit length/readability limits; keep primary filters in the URL or use saved server-side filter IDs.
- **Native `<dialog>` / platform primitives vs. full accessibility UI library:** Native primitives reduce bundle size, while battle-tested headless libraries (Radix, React Aria) handle edge-case focus/screen-reader bugs across browsers; match the app's existing stack.
