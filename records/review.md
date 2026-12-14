# Entaxis UI review

**Entaxis UI conformance.** The first review question has a positive answer on Linux. A typed definition produces a functioning chapter link in the real tutorial pipeline and an independently checked semantic observation. The [full page check](pages.md) now covers the overview and 14 chapters on web and Linux. SwiftUI conformance remains pending.

The [JSX and compiler checks](authoring.md) cover the standalone web build, starter kit, themes, form and grid search. The Linux proof uses the tutorial's page profile.

The [design](../entaxis-ui.md) specifies more than any individual target accepts. This review covers the two original views, the measured layout fixtures and the page profile. It does not certify arbitrary applications or full accessibility conformance.

## Review the evidence

Start with the [development guide](../DEVELOPMENT.md) and the [pinned distributions](../README.md).
The review checked the portable model in isolation, then each target closure. It regenerated
and compared both builds. A final comparison checked the definition, observation, source map
and manifest, tutorial inputs and site manifests, layout renders and lending assets against
reviewed records. Review semantic, visual and compatibility changes before replacing records.
A changed timestamp alone is irrelevant to a definition digest.

### Static and semantic fixtures

- **C01–C03.** [The independent expectation](../fixtures/portable.spec) checks the words, order, role, name and abstract route. [Delivery checks](../fixtures/delivery.spec) compare the specialized chapter projection with each shared program, host JSX binding positions and safe rejection of invalid input. [The integrated site](tutorial/README.md) exercises hostile titles and fails unresolved routes before file emission.
- **C04–C05.** [The keyed list fixtures](../fixtures/portable.spec) exercise focus, draft retention, removal, recreation and duplicate-key rejection. A rejected projection preserves the prior tree. Identity includes the call site and typed key, never the child's sorted position. A replacement has a fresh generation.
- **T01.** The static profile rejects a borrowing button with UI401. Projection rechecks the supplied program and its digest, including unavailable branches. The interactive compiler also tests an empty artifact map on rejection.
- **D01.** The [tools tests](../studio/analysis/entaxis-ui-tools.spec) check revisions, no-op edits, ambiguous expressions, multibyte offsets and scope. The formatting check ran the real formatter, moved the source positions by two lines, compared the semantic digests and recovered the original bytes. Compare the [source map](chapter/source-map.json) separately from the [manifest](chapter/manifest.json).
- **Composition.** Calls, selected branches, named slots, ordered text runs and named localized arguments have independent positive and negative cases. [Appearance checks](../fixtures/appearance.spec) include mode selection, inheritance, reduced motion, typed references, cycle rejection and contrast. Unknown backgrounds need rendered evidence. The actual tutorial owns its CSS values.

### Layout and browser observations

- **L01–L04.** [Allocation and placement](layout.md) cover weighted and capped Fill, a 20-unit deficit, unbounded dependency cycles, Stack, cross-axis sizing, fractional edges, scrolling, optional slots and thresholds below, at and above a breakpoint. [The live measurements](layout.jsonl) cover six diagrams in four browser configurations. The tolerance is one physical pixel per edge at scale one.
- **L05, A01–A02.** [The tutorial matrix](tutorial/matrix.json) records 24 width, direction, mode and text-scale combinations, two more at 375 pixels and six stress cases. The focused link is reachable by keyboard. The browser also tests clicking near the card edge. [Production results](tutorial/README.md) include CSS growth, unchanged scripts, axe and screen-only journeys.
- Browser model exploration from a disconnected driver leaves an unknown invariant verdict. [The driver report](layout.md) separates inherited mutation survivors and unreachable targets from the live comparisons. Keyboard automation, CDP and axe do not establish human screen reader behavior or manual zoom. Those reviews are open.

### Interaction and authority

- **I01–I03.** [The live lending run](library.json) covers double activation, two signed readers racing, and a lost acknowledgement followed by a failed receipt check. One request is in flight. Unknown outcomes disable submission until reconciled. The losing reader keeps the draft. The host rejects anonymous and unauthorized access and scopes receipts by caller.
- The [host model](../examples/library/entaxis-ui-library.spec) checks one loan and reachability for both members. The [client model](../targets/interactive/entaxis-ui-interactive.spec) checks a single flight. The bounded runs derived 15 host scenarios and 13 client scenarios, with zero targets unreached in each suite. The tests killed 20 host and 21 client mutants. [Run the library checks](../examples/library/README.md#run-the-checks) to generate the individual reports under `build/library/`.
- The isolated issuer exists only for this test. Each run creates a fresh signing key. The public verification key is supplied at startup. No private predicate, bearer, signing key or note belongs in generated artifacts or logs. A process restart resets the single-copy fixture. Production receipt persistence, key distribution and session policy remain application responsibilities.

### Direct browser HTTP

The [HTTP contract](../3-web/entaxis-ui-http.spec) validates a screen's request fields against
its service declarations. The [web target](../targets/web/entaxis-ui-http-web.spec) is opt-in.
An application writer checks `http_app_problems(app, opening)` before emitting
`http_app_script(app, opening)`. An empty opening disables the initial command. A declared
`refresh_link` identifies an existing same-page link that asks for current data. No catalog
writer changes its default transport.

An app may name a screen query in `session_read` and distinct required string fields in
`session_identity`. All uses of that query must have the same literal inputs. The client
compares its answer before writes, on refresh and after returning to a tab. An unavailable
or changed identity clears the form and answers. The optional `logout_link` broadcasts
a sign-out across same-origin tabs of the app. A successful identity read and a command
are separate requests. The server authorizes each command using its current credentials.

`session_precondition` names an optional closed record in every submitted command body.
The transport fills it from the verified identity fields. The service must compare it to
the authenticated caller before writing and return 412 on a mismatch. A 412 clears the
session without retrying. Without `session_readback`, this opt-in also checks identity
after the last screen query. It cannot detect a change that reverts between two checks.

`session_readback` names a required identity record on every successful data query
except the session query itself. The service derives it from the caller used for the read.
The client checks and removes that record before display, without an extra identity query.
A missing or mismatched record clears the session even if the cookie has switched back.

The HTTP suite passed 25 examples and 25 intercepted Chromium cases. Reproduce with
`task portable http-browser`. The [browser fixture](../fixtures/http/entaxis-ui-http-fixtures/browser.spec)
checks single submission, response loss, refusals, session expiry, invalid JSON, a failed
read after an accepted write, unexpected header input, path traversal, refresh, draft
retention, cookie swaps during a read or a write, a supplied precondition, missing readback,
simulated history restoration and two-tab logout. Unavailable query names appear in
`data-unavailable` on the app root. The browser and transport templates
stay as readable raw parts. Authorization, storage and replay require separate service evidence.

### Browser phone

The [phone contract and actions](../3-web/entaxis-ui-phone.spec) are opt-in. The
[browser target](../targets/web/phone.mjs) owns device permission, transport, playback
and disposal. Application code supplies a lease, authorized directory, authenticated
gateway and logout policy. See [the phone profile](phone.md) for wire and test details.

### SwiftUI evidence

The [SwiftUI emitter](../targets/swiftui/README.md) produces a package, chapter navigation, native lending session and XCTest sources. Linux checks source generation and byte stability. **Pending** covers compilation, test execution, actual navigation, live service integration, keyboard and VoiceOver, larger text, RTL, dismissal and focus on macOS. The macOS CLI has a separate installation check. No Compose or terminal target is claimed.

## Ownership and compatibility

- The portable owner maintains `entaxis:ui/1`, the constructor packages, projection, identity, diagnostics and measured layout. The application supplies routes, translations, assets, public snapshots and a trusted session. Only its host grants operations and commits state. The target owner maintains measurement, widgets, focus and transport. Fixture expectations remain separate from target generation.
- `headless/1` exposes semantic state and layout requests. `web-static/1` emits the chapter subset. Measured groups use the separate bounded [placement adapter](../0-spec/entaxis-ui-placement.spec). `web-interactive/1` adds the lending control. `swiftui/1` is a source-generation profile awaiting platform observations. Profile declarations describe required capabilities. Only observed passes count as evidence. Unsupported combinations fail closed.
- The schema, profiles and `ui-evidence/1` are versioned independently. Verified support covers the recorded toolchains. A change to identity, ordering, default sizing or event semantics needs a new incompatible version, paired fixtures, a semantic diff and a rollback. New capabilities require an explicit profile declaration. No compatibility alias is installed into the catalog. See [the ownership and migration inventory](migration.md).
- [Graduation](https://github.com/entaxis/.github/blob/main/GRADUATION.md) and [governance](https://github.com/entaxis/.github/blob/main/GOVERNANCE.md) require a separate release decision. The inspected Core and Realize source revisions carry Apache-2.0 licenses. Their code is consumed as distribution tools. Playwright and axe are test dependencies. Tutorial material is fetched from the pinned object for private comparison. Check rights and attribution for the catalog, tutorial, patch context, generated excerpts and browser artifacts before redistribution. This repository grants no new license. Public release, licensing and long-term maintenance ownership remain with the organization.
