# From UI declarations to browser checks

`entaxis-ui dev <project>` shows the component library, declared scenarios and
the most recent private review when one exists. A publisher gets a clean build
measurement on startup. It includes launching the build command, compiling
and writing assets into an empty directory. It excludes fetching dependencies,
clearing operating system caches and starting external services.
[The runner](../studio/web/entaxis-ui-runner.spec) gives this measure a lower
direction. Warm preview timings are separate.

## Where the behavior lives

| Owner | Responsibility |
| --- | --- |
| Application | Screens, business rules, domain components, representative inputs, disposable session and independent expected results |
| Core | Validate, run examples, check invariants, explore, derive scenarios, score and test mutants |
| Entaxis UI | Discover controls and use sites, project the model into interactions, measure and report coverage |
| Web target | Locate controls, drive a browser and check requests and visible results |
| Service | Enforce authorization, identity, validation, uniqueness and persistence |

[Surface](../0-spec/entaxis-ui-surface.spec) describes an application with an
ordered component graph. An app can instead use the catalog's `browser-app`
screens directly. [Journeys](../studio/web/entaxis-ui-journeys.spec) reads either
a published route manifest or a resolved `bapp_model`. No second screen
declaration is necessary. A static JSX site uses the component declarations
that Core already knows.

## One screen on Web and Headless

[Build the Books example](../DEVELOPMENT.md#build-books-from-source) with Entaxis.
Core owns the state, guards and finite choice domains. The [preview](../ui-preview.spec)
uses one successful, unreduced graph with one initial state, at most 1,024 states
and 16,384 edges. Missing reads, unbound operations, ambiguous gestures, unreachable
states and incomplete graphs fail the build. Only public display values and enabled
gestures belong in a preview. Both targets take the same checked playback with
its originating screen. The Web adapter serializes only the public controls,
initial index and frames. The graph and source locations stay in the review.
Use the service runner for persistence, identity and independent owner readback.

[Headless](../2-headless/entaxis-ui-screen-headless.spec) takes a shortest path to
each reachable state and appends every enabled gesture there. A missing transition
leaves the state unchanged. The owner scenarios cover explicit refusals, which Core
does not represent as graph edges. Save commits a draft. Cancel and Escape both
discard it. These are distinct UI gestures for the same operation.

[Web](../2-web/entaxis-ui-screen-web.spec) renders the same tree. The
[review](../runner/review.mjs) starts each path in a fresh document at 320, 375,
768 and 1280 CSS pixels. It compares values and disabled controls after every
gesture. The [Screen checks](../ui-screen.spec) keep three kinds of evidence
separate.

- DOM replay covers 88 paths per width, including 16 selections of the current
  option. A native select emits no change event for that selection.
- Keyboard replay covers the other 72 paths per width, reaching all 20 states.
  Playwright uses Tab to reach controls, A or O to choose Available or On loan,
  Enter to open, save or cancel, and Escape to dismiss. The driver checks modal focus
  and return to the opener. It records trusted events for comparison with each
  Headless path. Accessibility scans cover the closed and open dialog.
- Core derives 14 witnesses including four explicit refusals. Headless checks
  each step against the bound controls. Core also explores the model with 16
  random walks, depth bound 12 and seed 104729. These runs exercise the finite
  example. Persistent storage requires independent owner readback.

[Studio analysis](../studio/analysis/entaxis-ui-screen-tools.spec) associates
a component instance with its declaration, enabled states, transitions and value
count. The [acceptance checks](../ui-screen.spec) join that tree to measured
geometry and reject incomplete observations. A modal excludes inert background
controls. Native options have semantic availability through their choice and no
separate geometry. The rules minimize maximum reach and require active targets
of at least 44 pixels. Use `screen_inspect` to add application rules. Each site's
`screen_tuning` entry lists permitted changes. An empty list means no proposed
adjustment. Trials require a matching style rule and use the Studio scorer.
Recommendations leave the sources untouched.

For an adjacent choice, Studio types the initial if it is an ASCII letter or
digit unique among enabled options. For repeated changes with these keys,
Studio tabs away and back and checks focus before typing again. Other initials
use arrow keys, which can open the native picker on macOS. A selection that
fails to change as expected blocks the walk.

For a pager that redraws on navigation, pass the new pager, the previously
focused part and the new `{previous, next, size}` elements to
`restorePagerFocus` from [controls_module](../targets/web/entaxis-ui-surface-web.spec).
The [portable policy](../0-spec/entaxis-ui-surface.spec) keeps focus on an enabled
invoker, falls back to the reverse button at either end and uses the size control
when both directions are disabled. The host must capture the invoker before
redraw. Restoration respects a user who has already moved elsewhere.

## Run and replay stateful interactions in Studio

The [hosted example](https://entaxis.github.io/entaxis-ui/try.html) replays the
documentation site. [Install the UI add-on](../README.md#build-a-page) and the
[optional browser tools](exploration.md#verify-a-change-in-studio). Start in a
writable directory with no existing `books` folder. Work on a copy of the
included editor so you can reset it from the installed example.

```sh
cp -R "$ENTAXIS_HOME/entaxis-ui/examples/books" ./books
entaxis-ui dev books --ui
```

In a source checkout, `entaxis-ui dev examples/books --ui` opens the same
project. To prepare both Books and the disposable Shelf service, use the
commands below. Staging preserves matching files and refuses conflicting
content.

```sh
node runner/review.mjs --examples build/books
entaxis-ui dev build/books/project --ui
```

Choose **Run interactions**. Expand **Keyboard paths** for the order of
controls and each destination state. Control numbers are structural positions,
so neither field values nor record keys enter the trace. Expand a viewport
to review state checks and maximum reach in pixels. **Source** opens the declaring JSX in the component
library. **Replay** uses the same sources and color scheme with a fresh browser.
Changing either invalidates the run. Books exercises every path and keyboard
witness listed above. The 16 selections with no native event count only in
the DOM run.

Expand **Browser walks** for a viewport to follow a sequence of real
keystrokes. Each walk starts in a fresh document. Books runs 16 walks of
12 steps at each of four sizes, for 768 additional visits. These visits
can repeat a state. They do not increase the count of distinct witnesses.
The first failed step, its destination and the source of the affected
component help locate a failure that only occurs on a return visit.

Core supplies the reachable graph, witnesses, seed and exploration bounds.
[Headless](../2-headless/entaxis-ui-screen-headless.spec) uses the seed
to sample enabled keyboard moves on that graph. A walk ends at its depth
limit or when no keyboard move is available. The browser checks the event,
focus and resulting state, then measures the controls at the next animation
frame. A missing reading blocks approval and leaves peak reach unavailable.
These browser walks sample finite screens independently of Core's model
walks. They do not issue commands against a running service.

Try a focus regression in the writable copy. In a new `entaxis.ui.css` file
beside `books-app.spec`, make the Edit button shrink on keyboard focus.

```css
#editNorth:focus-visible {
  min-height: 0 !important;
  height: 20px !important;
  padding: 0 !important;
}
```

Run interactions again. With seed 104729, the first walk detects the small
target when the dialog returns focus at step 5. Open **Source** to see
the component, then **Replay** to repeat the failure. Remove the test rule
and start a new run to confirm recovery.

Studio discovers zero-argument functions returning a checked `BoundView` in
the package that owns the flow. Books uses its existing `entaxis.ui.json`.

```json
{
  "flow": "ui-books/Library",
  "journey": "change"
}
```

If you need to narrow the run to one finite screen, add
`"stateful": {"screen": "library_view"}`. An application with `surfaces()`
and `transport()` instead uses the composed controls. A view used to build
a dialog or header does not become an independent application. Its owner
can import `input_policies()` from the application's component library.

The [planner](../runner/plan.mjs) derives the graph, witnesses, walks and
control bindings on every run. Only use finite, public examples whose choices
fit this target. The target expects one select step per keyboard move. The
bound is 16 random walks at depth 12. A missing witness, state, observation
or control blocks approval. Paired stylesheet checks replay the original
screen and the candidate at the same steps and viewport sizes. A smaller
active control, worse reach or a new invariant violation blocks acceptance.
Parameterized publication changes
have no mapping to this screen profile.

For the served example, stop the first server and run
`entaxis-ui dev build/books/served --ui`. Its `stateful` setting selects
`{"fixture":"shelf"}`. **Run interactions** starts a temporary loopback
service with its own empty journal. The 18 states belong to the
[inline submission model](../runner/inline/entaxis-ui-inline.spec).
The [Desk and Shelf](../fixtures/http/entaxis-ui-http-fixtures.spec)
browser check covers one declared submission site.

- A changed session at submission yields HTTP 412. Desk drops the draft and
  shows the signed-out screen.
- A duplicate title yields HTTP 409. A fresh query after each refusal confirms
  that the stored rows are unchanged. The form remains available for a retry.
- A corrected submission must produce one accepted write, fresh browser data,
  an independent matching GET and the same result after a service restart.
  The form is measured at 390, 768, 1280 and 320 pixels without repeating the write.

**Replay** uses a fresh service. The observer never accepts an external origin
or credentials from Studio. Only identifiers, bounds, counts, source locations
and measurements enter the receipt. The synthetic review cannot approve a
change to another application. Use [served catalog apps](#served-catalog-apps)
for a separate disposable application fixture.

### Use another disposable owner

Keep the checked inline project. Replace the Shelf setting in its manifest
with `"stateful": {"owner": "example/Desk"}`. Set `ENTAXIS_UI_FIXTURE` on
the local driver to the absolute path of a trusted, regular `.spec` file
outside that project. The manifest cannot supply the path. The file declares
a catalog app, its placement and a zero-argument `studio_fixture()`. See
[Desk](../fixtures/http/entaxis-ui-http-fixtures.spec) for the complete example.

The owner supplies synthetic inputs, gateway identity, readback and optional
refusal examples. The driver builds the app from the declaration, starts the
placement on a loopback port and verifies the matching reads after reopening
its journal. A different owner or changed fixture invalidates replay.
[The reply model](../fixtures/http/entaxis-ui-replies.spec) exercises bounded
success, conflict, identity change, timeout and stale read choices through
Core's `explore.host`. Browser results come from the disposable service.

### Read the application inventory

[ReviewPlan](../studio/analysis/entaxis-ui-review.spec) keeps one decision per
site. Repeated uses of the same operation remain separate. The plan distinguishes
unbound actions, model witnesses, browser interactions, independent reads and
failures. A partial application remains incomplete even if every authorized
write passed. The related **Action evidence** view lists these decisions.

For composed surfaces, **Run interactions** discovers forms and derives model
trials without attaching to a browser preview. To exercise writes, pass a
disposable owner to the [edit driver](../targets/web/web-driver.mjs).
`deriveEdits({project, packageName, world, output, editCommands})` limits
editor trials to the named commands. Unknown, repeated or ambiguous grants
fail the plan. Unselected commands remain in the count. Autosaves and collection
pairs use their own grants. Store only stripped results in the Studio project.

## Route and control checks

The [planner](../runner/plan.mjs) asks Core to compile route checks through
the release catalog's `ui-journey` functions. `routeJourneys` takes the JSON
manifest filename and viewport strings such as `["1280x720","390x844"]`.
It includes aliases at the first size and the canonical path for each page
at subsequent sizes. The application supplies a session and safe path values.
`runArrival` measures navigation through the host's screen readiness check.

[runJourney](../targets/web/web-driver.mjs) also accepts the steps of an
existing `uj_journey`. It can press, enter, choose, inspect focus, check
visible and absent elements, inspect a table row and assert the current
screen. Targets use exact accessible names by default. A host may supply a
scoped resolver. Clock advancement, named secrets, checking for a leaked
secret and operation receipts require the corresponding host evidence.
Missing evidence, unknown actions and ambiguous controls fail the check.

## Responsive navigation

[The surface model](../0-spec/entaxis-ui-surface.spec) defines `panel_change`
and derives `panel_transitions()` from the presentation and event enums.
[The drawer fixture](../fixtures/navigation.spec) lets Core explore the
finite policy without a browser. It checks where focus should move.
[Browser tests](../targets/web/navigation-test.mjs) check where it lands.

Emit `navigation_module()` and `navigation_css()` from
[the web target](../targets/web/entaxis-ui-surface-web.spec) with the
other generated assets. The module exports three functions.

- `navigationSection({name, label, links}, link)` takes a stable section name.
  Supply a link factory that returns an anchor for each permitted item.
  Omit a link by returning nothing. Use `aria-current="page"` for the
  selected link. Search matches each item's label and optional synonyms.
- `navigation(groups, label, prompt)` takes a document fragment of sections,
  the navigation landmark's name and the search field's name.
- `bindDrawer(root, button, panel, view)` connects the host button to the
  panel containing the navigation. Reuse a view object across redraws to
  restore search, focus and open groups. Change it on navigation.

The host shows the button at its compact breakpoint and hides the compact
panel unless it has `data-ui-open`. The expanded layout hides the button.
Theme `--ui-nav-column` and `--ui-nav-target` to change the default 8rem
minimum column width and 44px minimum link height.

Pass `{trigger, region}` selectors to `observePage` for the disclosure.
For a closed compact drawer the driver checks the button's association,
opens with Enter, measures the panel, closes with Escape and checks focus
return. The page tree shows keyboard evidence only for tested visits.
History counts those visits separately from visible controls, maximum reach,
page scroll and scroll regions. An expanded visit skips the keyboard probe.

## Compact filters and row actions

The [Books fixture](../fixtures/action-inventory.spec) gives a `FilterBar` and
a `Collection` one JSX page. The same row command and its confirmation are
discoverable in every layout. [Contract](../ui-proof.spec) checks the finite
focus and layout policy. The [browser checks](../targets/web/navigation-test.mjs)
exercise the emitted module at 375, 768 and 1280 pixels.

Emit `controls_module()` from
[the Web target](../targets/web/entaxis-ui-surface-web.spec) once per renderer.
The following two bindings belong at the control construction sites in the
renderer. Application pages keep their existing declarations.

### FilterBar

Append search and the always visible controls first. Call
`bindFilters(bar, fields, {get, memory}, key)` in place of the old folding
loop. Append Clear and other actions as usual.

- Each field has `{node, binds, pinned?}`. Pass the original element and its
  list of binding paths. A pinned field stays visible. A group folds as one
  unit. The summary counts distinct active bindings among the folded fields.
  A nonempty array counts once. Blank text, an empty array, false and absent
  values are inactive. Zero is active.
- `get(path)` reads the current value. `memory` is the view's map. Use the
  same stable `key` across redraws. Clear removes the key when it resets the
  host's bindings. Keep the existing `data-bind` keys on inputs and Clear
  for focus restoration. If Clear disappears on reset, focus moves to the
  visible disclosure, search or the first available control, in that order.
  The host owns history and redraws after navigation.
- The fifth argument accepts `{maxWidth, label, active}`. The default folds
  all unpinned controls up to a bar width of 600 pixels. A wider bar shows
  up to four. With more than four it keeps the first three inline. Supply
  a localized label and `active(count)` for the text inside the parentheses.

### Collection

Call `bindRowActions(group, {primary, label})` once after adding the row actions
and before any expansion toggle. Put the stable `data-ui-path` on the row.
Supply the primary button when it differs from the first ordinary button.
The optional label defaults to “More actions”.

Only secondary buttons go into the native popover. A button can be a direct
child or the sole child of its action marker. Choices, toggles, uploads and
the primary command stay inline. Existing handlers still own confirmation,
the command and its result. Browsers without popover support retain inline
buttons. Use the theme's `[data-ui-trigger]` and `[role=menuitem]` selectors
to style the affordances.

Enter, Space or an arrow opens the menu. Up and Down wrap among enabled
commands. Home and End go to the ends. Escape returns to the trigger. Tab and
outside clicks can leave. The visible trigger receives focus before a command
opens its dialog. If a redraw replaced that trigger, closing the dialog can
restore focus only to a unique matching row.

[Studio's driver](../targets/web/web-driver.mjs) follows the original action
path to its owning popover. It verifies the trigger association before acting.
The [integrated checks](../runner/interaction-test.mjs) exercise a reordered
row, a missing row, a record edit and confirmed removal. The extra disclosure
does not add an owner command or a new operation site.

## Served catalog apps

Use a **disposable local service**. A run can write data. Keep inputs in a
private build directory outside the web root. The optional direct HTTP
writer provides the binding and session functions in the following query
projection. The runner consumes the resulting JSON, independently of the
writer. The example uses a screen named `shelf`, a button named `add` and
the table query element `count`.

```spec
{
    model: bapp_model(app),
    bindings: http_app_bindings(placement, pluck(http_app_uses(app, opening), "name")),
    session: http_app_session(app),
    policies: input_policies(),
    readback: {"shelf/add": {element: "count", rows: "books"}},
}
```

`input_policies()` is a map keyed by operation. For a complete inline
submission use `partial: false` and one field per entry or choice. A field supplies
`max`, `message` and `samples` with `initial`, `change`, `canonical` and optional
`invalid` and `conflict`. Keep the expected stored value independent from
the normalizer. Only `change` and `canonical` participate in this inline check.
Use `public_inputs` to omit the test samples from any browser payload.

Optional text entries take explicit string samples. A choice uses a distinct
list of string options. Its `change` and `canonical` must name the same option.
Select an operation without editable controls with `{partial:false,fields:{}}`
and an explicit result assertion. The absence of a policy leaves it pending.

Use Node with Playwright and its Chromium installation for this development
check. Set `ENTAXIS_HOME` to the unpacked release and make Playwright available
to Node. The running application needs neither package.

```sh
node targets/web/inline-review.mjs build/private-review.json http://127.0.0.1:8080/
```

The [host](../targets/web/inline-review.mjs) creates a fresh browser context.
It allows a second API port on the same loopback host through the declared
transport base. The gateway supplies the session. The checker verifies a
distinct new row, one expected POST, the displayed result, a fresh browser
GET and an independent GET. It checks declared session preconditions and
session fields on the returned records when configured.

Set `ENTAXIS_INLINE_DIGESTS=1` to bind each private stdout receipt to the
complete JSON answers used by that submission. Its `proof` has four digests.
`viewer` uses the browser's checked session response immediately before
submission, or JSON `null` without a session check. `before` and `fresh` use
the independent query before and after the write. `browser` uses the
post-write query in the browser. The option makes no additional requests.

Each digest is lowercase SHA-256 of compact UTF-8 JSON with no final newline.
Sort object keys recursively in JavaScript string order, including numeric
keys, and retain array order. Encode keys and scalar values with
`JSON.stringify`. Numbers must be finite and integer values must be safe
JavaScript integers. Keep stdout private. The review and component trees
omit these digests. The caller must compare them with independent evidence
for this run. Equal content alone cannot distinguish repeated runs.

- Omit `rows` for a bare list or map. Use `rows` for a named collection.
- For a map, `key` names the form field represented by the map key.
  `fields` maps remaining form field names to row properties.
- For a projected result use `expect.fields` instead of input mappings.
  Supply a nonempty object of literal field values, including any expected
  state or counts. With `expect.key`, the checker selects that exact key in
  the named collection. Without it, fields belong to the response itself
  or its member named by `rows`. The initial independent read must differ.
  The panel must display the new key or a changed scalar value. The browser
  read after the successful POST and an independent fresh read must each
  match every declared field. The POST still includes all bound inputs and
  the configured identity assertion.
- Use a top-level `order` for operations that depend on each other. Include
  each readback ID exactly once. Otherwise the checker sorts IDs. Each
  operation opens a fresh page in the same disposable browser context.
  The previous page stays read-only throughout its inspection until close.
- Row and context arguments still require a bound fixture. Unselected
  operations stay pending. Set
  `ENTAXIS_REQUIRE_COMPLETE=1` to fail on pending operations.
- The driver never visits external links automatically. A visible control
  alone does not establish an expected business result.

For example, a form creates a named entry and a second button confirms it.
Both queries belong to the same screen as their respective controls.

```spec
{
    order: ["shelf/create", "shelf/confirm"],
    readback: {
        "shelf/create": {
            element: "books", rows: "items",
            expect: {key: "book-1", fields: {title: "Ink", edition: 1}},
        },
        "shelf/confirm": {element: "result", expect: {fields: {state: "confirmed"}}},
    },
}
```

## JSX form components

Define the editable fields once in the application library. Use the existing
kit `Form` and name the owner's rules on field slots. A component can wrap
a slot and forward its arguments. The [checked example](../fixtures/fields.spec)
also includes two independent forms in one package.

```spec
component BookFields() {
    <Form id="book" label="Book">
      <Host role="field" name="Title" id="title" label="Title" />
      <Host role="field" name="Topics" id="topics" label="Topics" variant="tags" />
    </Form>
}
```

In the same application, use the declaration for both commands. The
[form package](../1-kit/entaxis-ui-forms.spec) expands the reachable JSX
using Core declarations. Each field inherits its rule and control name.

```spec
let book = jsx_fields("library", "BookFields", {
    Title: {required: true, max: 80, message: "Enter a book title."},
    Topics: {limit: 5, max: 24, message: "Use up to five topics."},
});
let policies = {
    "library.add": book,
    "library.edit": merge(book, {partial: true}),
};
let result = compose_forms(units, policies, stores);
```

Pass the existing [record declarations](#confirming-saved-records) as
`stores`. Require `result.code == ""` before publishing. Use `result.units`
for rendering, library references and scenario derivation. Retain samples
in the model. Only `public_inputs(policies)` goes to the application.
The Components view shows the order, command uses and local rule previews.

An application authoring a new surface can use `form_controls(path, book)`
directly. Composition over an imported surface requires the same field names,
types and paths. It preserves exact hidden record and parent bindings from
the owner. Missing, shared or conditional lists, unknown parameter bindings,
unreachable uses and ambiguous command spreads prevent publication. This
record profile supports single-line text and lists of labels.

### Autosaving JSX groups

Use the [group contract](../fixtures/fields.spec) for a form that loads one
document and saves one member per change. The group ID selects its section.
The prefix maps local field IDs to nested members such as `options.delay`.

```spec
component OptionsGroup() {
    <Form id="options" label="Options">
      <Host id="delay" role="field" name="Delay" variant="number" label="Delivery delay" />
      <Host id="enabled" role="field" name="Switch" variant="toggle" label="Enabled" />
    </Form>
}
```

Register each control once. Reuse its static host name for the same
contract wherever it occurs. Give different limits different control names.

```spec
let options = jsx_group("library", "OptionsGroup", "options", {
    Delay: {kind: "number", range: {
        minimum: 2, maximum: 60, required: true, unit: "minutes",
    }},
    Switch: {kind: "toggle", nullable: false},
});
let result = compose_layouts(units, policies, stores, {"preferences.Save": options});
```

Use the same checked result for the site, component library and exploration.
Composition requires a static read, a single literal group with `on_change`
on the form and group, and matching identities, paths and types. It preserves
the help, read arguments and change command. Conditional fields, additional
groups, unsupported behavior or conflicting control definitions fail the build.
Set `nullable: false` for a switch that requires a boolean. Both `true`
and `false` are valid. A switch accepts a stored `null` by default.
Give switches with different nullability distinct component names.
Numbers use `range.required` to specify whether the field may be cleared.
The owner still decides which commands can write and validates each patch.

#### Shared save commands

When one command saves several documents, select the JSX group by the
declared read. For example, delivery and reminder settings can use the
same controls in different orders. Both forms here save through
`preferences.Save`. The two layouts come from `jsx_group`.

```spec
let result = compose_bindings(units, policies, stores, [
    {
        command: "preferences.Save",
        read: {view: "preferences.Load", params: {key: "delivery", scope: "team"}},
        layout: options,
    },
    {
        command: "preferences.Save",
        read: {view: "preferences.Load", params: {key: "reminder", scope: "team"}},
        layout: reminders,
    },
]);
```

Each selector matches the view and the complete map of static string
arguments, independent of order. Use `params: {}` for a read without
arguments. Omit `read` only for a command with one layout that applies
to every use. A duplicate or overlapping selector fails with
`invalid-form`. An unknown or dynamic read on a selected form fails with
`incompatible-form`. An unused binding fails with `unbound-form`. Each
failure returns zero publishable surfaces. The [examples](../fixtures/fields.spec)
also check that the original read, write and unrelated terms stay intact.

The selector checks the declaration at build time. The owner adapter
must still verify that the returned record matches the requested identity
before enabling edits. The component library receives the layout and
field contracts without the selector arguments.

#### Web controls

The [web target](../targets/web/entaxis-ui-surface-web.spec) exposes
`acceptsGroupValue(field, value)` to check loaded data before opening a draft.
For numeric fields `bindInteger(input, field.range, {hint, error})` attaches
the limits and accessible feedback. Call its returned reader on input. A
whole number is a value, `null` clears an optional field, and `undefined`
blocks submission. The host retains draft and rollback ownership.

## Required fields

The service owns the command contract. An importer can project mandatory
members without defaults into a map keyed by qualified command name. Keep
optional members out of each list, including optional updates. Preserve
commands with no mandatory members as empty lists.

```entaxis
let inputs = {"library.add": ["title", "shelf"], "library.edit": ["id"]};
let form = {
    does: "library.add",
    fields: [{field: "title"}, {field: "shelf", as: "choice"}],
};
let coverage = form_requirements(form, inputs);
let projected = form_with_requirements(form, inputs);
```

[The portable surface](../0-spec/entaxis-ui-surface.spec) reports a known
contract, editable controls, bindings and unresolved members. Check these
before publication. A binding can still fail at runtime. Supplying a boolean
permits false. A required array can be empty. Toggle, multiple choice,
composite, hidden and custom controls need their own rules. A partial input
map cannot replace a complete normalization policy.

The projection marks scalar fields on the form, groups and tabs. Nested
forms get their own projection. It retains explicit constraints. Only the
resulting controls need to reach a target. The owner enforces the request.

On web, [input_module()](../targets/web/entaxis-ui-surface-web.spec) exports
`bindChoice(select, options, {required, placeholder, read, change})` and
`bindRequirement(input, field, {optionsReady, note})`. Pass the current
selection through `read` and accept typed values in `change`. The latter
also receives a restore function. Pass an empty list on a failed required
choice read. Use the returned readiness flag and an inline note to expose
unavailable choices. Keep that control focusable and validate the form before
dispatch. A service adapter should resolve selections against fresh data.

[deriveEdits](../runner/plan.mjs) discovers marked controls from the same
compiled surfaces. Give [exploreEdits](../targets/web/web-driver.mjs) a
`requiredOwner` with `visit(page)` and `settled(page)`. Set `simulation: true`
for a simulated host. Use a disposable loopback browser with service workers
blocked and external traffic denied. A review restricted to marked controls
can also call `verifyRequiredForms({page, origin, requirements: plan.requirements, owner})`.
The driver leaves the test tab blank after the last submission.

**Required fields** in Scenarios separates blank submissions from individual
omissions. Each omission starts fresh and supplies values for its siblings.
The driver checks control reachability, missing values, focus and attempted
writes. A missing sibling value leaves the individual test pending.

The planner follows declared opening actions through collections, tabs and
nested dialogs. It selects a unique shortest path, preferring fewer row or
visibility prerequisites. Cycles, ambiguous choices and actions that also
dispatch commands cannot provide a path. The browser uses one eligible
fixture row throughout an omission test, waits for reads and checks focus
and draft preservation when a child closes. Row keys stay out of receipts.
Absent rows, unmet guards, seeded edits and unsupported groups remain visible
as gaps. A missing unconditional control fails the review. The driver
decides that when the owner reports the page settled and the tab panel or
dialog no longer carries `aria-busy`; it waits on no clock for a control
that mounts later. A write the guard refuses ends the review at once, also
when the page keeps its dialog open after it.

The counts describe the marked controls. Keep the importer's unresolved
members and unknown commands separate. A refusal earns no saved-change or
owner coverage. See the [synthetic browser checks](../runner/interaction-test.mjs).

## Confirming saved records

A command can return an ID before its owner exposes any stored result. For a
record editor, publish a [RecordStore](../0-spec/entaxis-ui-surface.spec) for
each collection with a declared detail view. Reuse an existing association
when available. Unavailable names are empty strings. A list without a detail
view supplies no confirmation. Deletes use a different [collection check](#collection-journeys).

```spec
let books = {
    rows: "books",
    detail: "book",
    key: "id",
    parameter: "bookId",
    parent: "shelf",
    create: "add",
    edit: "revise",
    remove: "remove",
    normalize: {title: "trim", tags: "labels"},
};
let checks = record_confirmations([books], routes.commands, routes.views);
require checks.valid else invalid-records;
```

[Portable checks](../0-spec/entaxis-ui-surface.spec) use a returned identity
for creation and the submitted identity for an edit. The record's key and
the names of the write and read parameters can differ. The parent's key
travels separately. `record_input` implements optional field normalization
before sending. `trim` removes surrounding whitespace. `labels` trims a
text list and drops empty and repeated entries in first-seen order.
`lowercaseLabels` lowercases each nonblank label and drops repeats,
retaining whitespace in the surviving strings.
`record_matches` compares the one observed record with the submitted
projection. An absent field differs from a field set to null. Unsubmitted
siblings can change. Lists and nested field values must match exactly by default.

The [web target](../targets/web/entaxis-ui-surface-web.spec) checks the
association against the host's route registry. It requires a unique POST
to the collection or a PUT or PATCH to the member, and a matching GET to
the member. The full parent path and visibility must agree. Publish the
validated `checks.bindings` and append `confirmation_module()` to the
connected client. Pass the original view name and parameter map to the host.
No credentials, URL construction or application storage belong to the UI rule.

```js
async function save(binding, command, draft, baseline) {
  const owner = {read, current}
  const submitted = await prepareRecord(binding, draft, baseline, owner)
  if (!submitted || !current()) return "blocked"
  const answer = await send(command, submitted)
  return await confirmRecord(binding, submitted, answer, owner) ? "saved" : "unconfirmed"
}
```

The host selects a binding by command before submission. It authorizes
each operation, rejects refused replies before unwrapping them and pins
the session to the submitting principal. `current()` must return true
before and after the read. `read({view, params, refresh: true})` must fetch
fresh rows from the owner. Bypass caches and older in-flight requests.
Never reuse the write reply. The web target accepts nonempty, safe path keys and
safe integer IDs. It refuses fractional or ambiguous keys, failed reads,
missing or duplicate rows, and contradictory totals.

Close the editor only on confirmation. Otherwise preserve non-secret
draft values and announce the uncertainty. `reportFormMessage` in
`input_module()` reveals an error without moving keyboard focus.
An unconfirmed write may have taken effect. Never retry it automatically.
A matching read does not prove durability across restart or causality.
The [browser tests](../runner/interaction-test.mjs) compare the portable
and web results on the same nested record examples and check session
changes, unavailable evidence and a narrow viewport.

### Replacing child records

Some owners recreate children with new keys on each save. Declare the
editable members once on the parent. The following example accepts a
different order for parts and preserves the exact content of each part.

```spec
let edition = merge(books, {
    writable: ["title", "tags", "parts"],
    collections: {parts: {generated: "id", ordered: false, replace: true}},
});
```

- `writable` selects the fields the owner accepts. Parent and edit keys
  travel separately. The projection omits computed fields such as timestamps.
- `generated` removes only the named child key from the write. Each observed
  child must carry a valid, distinct key. `ordered: false` accepts
  permutations while checking duplicate counts, nested values and nulls.
- `replace: true` means that omitting the collection could erase it. Bind
  the form to the actual detail snapshot. Pass that snapshot as `baseline`,
  or pass the original row for a direct action. For scoped replacements,
  the baseline must carry the parent separately from the record key.
  An explicit `[]` can clear
  all children. An absent collection blocks the edit.

The portable `record_precondition` derives the values to check against a
fresh detail read. `prepareRecord` applies that check before the write,
including the original values of submitted siblings. A missing baseline
field, a disagreement or a failed read blocks submission. Creation skips
this read. Every successful write still requires separate confirmation.
An editor that transforms rows should use `recordCollectionMatches` to
check a round trip before accepting the source rows. Refuse an edit that
would silently discard information.

The service must enforce its own revision or conditional write to cover a
concurrent update between this check and the write. The browser check
alone cannot close that interval.

## Partial updates

[edit_inventory](../studio/analysis/entaxis-ui-edits.spec) counts the possible subsets
of editable fields at each command site. A form with four editable fields
has 16 subsets including unchanged. This inventory includes conditional
fields. A subset can be structurally possible and still require an additional
owner fixture or an unreachable condition.

[Editor](../runner/edits/entaxis-ui-edit-model.spec) takes a finite
[profile](../runner/edits/profile.json). It explores sparse and populated
records with keep, change, clear, invalid and conflict inputs where applicable.
Core checks all reachable states of that model without reduction. It also
runs seeded walks, derives shortest witnesses and audits mutants. Refused
steps and intermediate states have model evidence. Complete submissions
become browser cases. Several witnesses can share one submission.

### Disposable record editors

For a collection with Create and Edit dialogs, register one set of fields
on the two commands. Mark the edit policy `partial: true`. The
[inventory](../studio/analysis/entaxis-ui-edits.spec) joins the edit to its direct
row action, list read, hidden route parameter and matching creation form.
The [target](../targets/web/web-driver.mjs) resolves the published
`RecordStore`. A row key may differ from the route parameter. No application
test code needs to name the button, record ID or URL.

```js
const plan = deriveEdits({project, packageName, world, output})
const observe = observeForms(measurementDirectory)
const report = await exploreEdits({
  page, origin, plan, observe,
  recordOwner: {
    simulation: true, transport, visit, settled, read, write,
    conflicts: [409],
    refusal: async response => (await response.json()).reason === "duplicate"
  }
})
requireSelected(report)
publishReview({project, source, plan, edits: report, spacing: observe.results})
```

Provide this capability **only on a disposable loopback owner**. It authorizes
fixture creation and updates for the selected partial forms. Disable service
workers and confine the session to that owner. Destroy its data after review.
The driver never picks an existing row or infers deletion rights. The
separate collection journey needs explicit authorization to remove a row.

- `read({method, path})` returns the complete, freshly fetched list or the
  detail record. Refuse truncated lists. `write({method, path}, fields)`
  returns the created or updated record including its identity. The host
  authenticates the requests and verifies the response envelope.
- Declare the statuses and machine reason for a uniqueness refusal. A
  formatted conflict sample uses `samples.conflict` for the draft and
  `samples.conflictCanonical` for its wire value. The driver creates a
  second, occupied record only when needed. Supply
  `uniqueKey(command, field, value)` when the service compares a canonical
  value. Mixed or ambiguous matches refuse setup. A duplicate must keep the
  dialog open. The next valid witness corrects those same fields. The driver
  reads the saved record, reopens it and restores the baseline.
  The web target's
  `duplicateFeedback(policy, input)` implements `duplicate_feedback`.
  One eligible field receives its message. Multiple candidates require
  form-level feedback. A null result leaves the refusal with the owner.
- The target accepts a single list GET, creation POST, and detail GET
  and PUT or PATCH ending in the declared parameter. It independently
  verifies the new ID and checks typed fields and unchanged rows after each
  submission and restore. `volatile` can name owner-maintained metadata such
  as an update timestamp. Identity and edited fields must remain observable.
- The browser uses a keyed row action, a dialog with labelled fields,
  one submit button and Escape dismissal. A write requires a permit for
  one exact method, path and JSON body. Invalid and unchanged drafts get
  none. Rejected drafts retain their values and show feedback.
- `observeForms` records a separate spacing search for each editor path.
  The private plan contains sample values. Publish the stripped review only.

The [book fixture](../runner/interaction-test.mjs) checks two controls, a
different key and parameter, duplicate feedback, wrong IDs, malformed tag
arrays and unauthorized writes. A completed graph covers the chosen input
classes and event order. Other orders and arbitrary strings remain open.

## Autosaving forms

Select the commands that may write to a disposable owner. The surface
already declares the form, read, literal path arguments and controls.
Use a private plan directory and a fresh browser context with service
workers blocked. The owner supplies the same session, navigation and
independent read used by the other browser journeys.

```js
const plan = deriveEdits({
  project, packageName, output, autosave: ["preferences.Save"],
  autosaveCoverage: "transitions"
})
const report = await exploreEdits({
  page, origin, plan,
  autosaveOwner: {transport, visit, settled, read, simulation: true}
})
requireSelected(report)
```

The [model](../runner/autosave/entaxis-ui-autosave.spec) represents each
field by its initial value or one alternative. Core derives action names
from the initial map keys, checks all reachable states and adds an unknown
key for refusal testing. The same Core graph supports two browser walks.

- `"states"` is the default. A reflected Gray code visits every configuration
  once. With three fields it makes eight edits.
- `"transitions"` requires an owner marked `simulation: true`. The Entaxis
  function `transition_cycle` traverses every directed change once. Three
  fields give 24 edits across those same eight configurations. At the limit
  of ten fields this makes 10,240 edits, including the return to baseline.

The driver checks every step against Core before letting the browser write.
It checks the order again on the receipts, including the final reload. Two
edits reaching the same configuration count separately when they start in
different states. The structural coverage score counts that configuration
once. Other values, concurrent edits and arbitrary sequences of changes
require separate tests.

The current profile accepts one to ten unconditional, labelled controls
in a flat form or flat groups with `save: "on_change"`. Supported kinds
are toggle, integer number, single choice, plain text and tags. `new` is
reserved for Core's unknown field. Dynamic groups, tabs, missing controls
and fields without a reversible alternative fail selection. Unselected
sites stay in the application inventory.

The [web driver](../targets/web/web-driver.mjs) accepts a single declared
PUT or PATCH route and a GET. A dotted field submits only its nested member.
Use `carry: ["namespace"]` for constant identity fields carried from the
original row. If GET wraps a record, supply `unwrap: reply => reply.item`.
The independent `read({method, path})` returns the record directly.
After the write succeeds the app must initiate its own fresh GET before
the owner's `settled` resolves; the driver waits on no clock for a later
one. Both reads must match the complete expected row, including untouched
members.
Every visible value is checked after each step. The final reload must
restore the original form and record before any coverage is credited.
For a selected bounded integer, Entaxis derives attempts below and above
the limits, a fraction and a blank for a required field. The driver
checks the declared limits and the component identity, denies writes,
checks the specific browser refusal and its linked visible error, then
reloads and rechecks the owner after every attempt. **Integer limits**
reports these cases separately from the Core graph and successful saves.
Receipts identify fields and refusal classes without including draft values.

**Autosaves** shows the field and the source and destination state numbers.
**Run** replays a shortest path to the source state in Core and then the
recorded change, even for an edit that restores the initial state. Old
reviews without transition identity can replay only the destination state.
Repeat the disposable review for fresh HTTP proof.

## Collection journeys

For a disposable surface application, pass the permitted command pairs to
[deriveEdits](../runner/plan.mjs). No page names, selectors or ordered test
steps are needed. The owner supplies a complete independent list read.

```js
const plan = deriveEdits({
  project, packageName, world, output,
  collections: {"books.Create": "books.Remove"}
})
const report = await exploreEdits({
  page, origin, plan, owners,
  collectionOwner: {transport, visit, settled, read, simulation: true}
})
requireSelected(report)
```

[The planner](../studio/analysis/entaxis-ui-edits.spec) finds the opening action,
form fields, visible text column, list query, row identity binding and
confirmation in the same surface. It rejects ambiguous pairs. This adapter
supports a single flat text or tags form with at least one visible text
column, an unparameterized list GET, a JSON POST and a DELETE ending in a
single row parameter. Supply canonical field samples through the input
policy if the default examples do not fit. The browser must send those
canonical values. Keep all test samples private.

The host provides a fresh loopback session and a checked transport.
`visit(pageId)` and `settled(pageId)` open the page and await its normal
ready state. `read({method, path})` returns the complete array of stored
rows from a fresh owner request. Reject incomplete or paginated results.
The host must disable service workers and restrict network requests to the
isolated fixture. An optional synchronous `allow(method, path)` can exempt
a specific supporting POST such as a subscription handshake.

Supply the complete `transport.commands` table to each surface review.
The [web driver](../targets/web/web-driver.mjs) rejects a declared command
even when the HTTP binding uses GET, HEAD or OPTIONS. The check covers
browser requests during setup, navigation, field validation and readback.
An application that handles a blocked request still fails the review.
The host remains responsible for isolating the service, redirects, direct
API calls made outside the browser and routes absent from the declaration.

Core derives a completion witness from the [collection model](../runner/collections/entaxis-ui-collection-model.spec).
The [web driver](../targets/web/web-driver.mjs) follows that witness.
It requires exactly one new row, unchanged previous records and a match on
every saved field. It checks the visible row after reload, cancels removal,
reads again and confirms removal of that same identity. A final independent
read must recover the original collection. A transport acknowledgement with
no new row stops the journey before removal. By default, the runner uses
`collectionCoverage: "full"` for one populated creation and one confirmed
removal per pair.
`requireSelected` checks the planned receipts. `requireComplete` also requires
zero outstanding structural combinations across the application.
The inspector replays the model locally. Repeating the writes requires
another isolated browser run.

### Creating records with optional fields

Set `collectionCoverage: "subsets"` in the same `deriveEdits` call to check
every combination of supplied and omitted fields. The owner must declare
`simulation: true` and explicitly permit the command pairs. Each form
starts blank and has one to eight unconditional text or tag controls.
The identifying list column must reference a required text control.

The [draft model](../runner/collections/entaxis-ui-creation.spec) takes
only the field keys and required flags. Core explores one Boolean choice
per field in declaration order. The planner projects the terminal states
of the checked graph and verifies the entire set before the first write.
With a required title and two optional fields there are eight drafts.

- Four drafts include the title. Each must send only the selected keys
  and their expected canonical values. The full collection journey runs
  for each draft, including both independent reads around cancellation
  and restoration after deletion.
- Four drafts omit the title. The browser must focus the first missing
  required control, retain every draft value and issue no write. A fresh
  read must match the complete original collection.

**Collection journeys** shows the fields present and omitted.
**Run** replays that draft in Core. **Core witnesses** includes the
shared create, cancel and delete sequence. A blocked draft proves the
refusal only. The saved-change KPI credits four successful combinations
and one deletion in this example. The other four combinations stay
pending for saves. The model uses one representative value per field
and does not explore input order or server defaults for omitted values.

## Evidence and optimization

`publishReview` writes `build/ui-review.json` atomically. It checks the source
manifest recorded before derivation. The inspector compares the current
set of project specifications and their contents, marks changed inputs and
separates pending change sets from executed browser cases. Reload after a
new review. Keep build files private. The source hash excludes the deployed
service, external assets and dependencies. Verify those separately.

An application can supply a Core score with lower-directed `runtime` and
`total` file counts. Its metaspec owns source roots and generated-file
exclusions. [Spacing](../studio/analysis/entaxis-ui-spacing.spec) compares a Core grid
search and an adjacent hill climb using the same measurements. Clipping,
overflow, visibility, control size and reach constrain the results.
The comparison leaves application files unchanged.


## Running a review

Use the current CLI with a review created by the same version. **Scenarios**
can run an individual Core witness, every matching witness or the model
paths and transitions underlying the selected browser cases. Filtering
applies across the whole category. **Check every command** tries every
ordinary graph action at every reachable state, including refusals. Inspect
a refusal to see its trace and guard. A matching refusal passes the check.
The worker uses Core's browser `app` operation. It verifies states, checks
the transition against the graph and compares refusal reasons wherever a
derived witness supplies one. Synthetic idle and deadlock edges are excluded.
The matrix requires one initial state and deterministic command edges.

Core owns the finite choices. The editor uses enums and checks applicability
against the current field in a guard. A separate owner can declare
`explore.inputs` once for a part operation. Independent choices form a
product and a list of records retains correlated tuples. Pre-search
`inputs_with` cannot supply a new domain at every step. Core's graph
records accepted transitions. The evidence includes graph and derivation
bounds, unvisited targets, walk counts and mutation outcomes. Browser
replay uses a stripped field profile. It has no sample strings or access to
the owner. Fresh HTTP and persistence evidence requires the isolated driver.

### Standalone catalog review

For a served catalog app without a UI publisher, pass the browser driver
a new private output directory alongside the private plan and disposable
application. Use the same Entaxis release and Playwright as the browser tests.

```sh
node targets/web/inline-review.mjs "$PLAN" "$DISPOSABLE_URL" "$REVIEW"
entaxis-ui dev "$REVIEW" --ui
```

The optional third argument produces a self-contained review project.
The ordinary two-argument driver keeps its existing output. The review
records declared screen and action names, step kinds and structural
measurements after independent readback. The three viewports reuse one
submission per checked site. The export replaces component identifiers
with structural positions. Form entries, owner responses, private routes
and sign-in data stay out. The included model checks the order of submit,
readback and viewport observation. Derived scenarios exercise that model.
Only the original service check executes the application journey. Keep
the review private. It needs no deployment or second site publisher.

## Static publications

The [static browser driver](../targets/web/static-review.mjs) measures an existing local
HTML directory. Use Node 22 or newer and install Playwright with Chromium. The driver
uses the packaged Core WebAssembly interpreter and reads the Playwright package through
Node's normal lookup or `NODE_PATH`. It respects `PLAYWRIGHT_BROWSERS_PATH` and an
optional `CHROME` executable. No live application, account or browser profile is required.

Use [automatic interaction discovery](exploration.md) to visit the publication and
exercise supported local controls without writing a plan.

```sh
node targets/web/static-review.mjs auto public run
```

Or write a JSON plan naming the relative pages and every desired viewport.
Add `"derive": true` to combine automatic discovery with these settings.

```json
{
  "viewports": ["390x844", "1280x800"],
  "pages": [
    {"name": "start", "path": "/index.html"},
    {"name": "guide", "path": "/guide/index.html", "ready": "main",
     "tabs": "nav.tabs a[href^='#']",
     "responsive": [{"narrow": ".compact", "wide": ".expanded"}]}
  ]
}
```

```sh
node targets/web/static-review.mjs plan.json public run
node targets/web/static-review.mjs plan.json public comparison candidate.css
```

Each run needs a fresh output directory. The browser resolves requests from the
local files, blocks network access and uses a separate context per arrival.
Missing input or evidence, inaccessible resources and unexpected navigation stop
the run. Each requested sample gets a private measurement tree under `build/ui-tree`.
The shared inspector reads `build/ui-review.json`. Read `build/static-review.json`
for the gate result and per-viewport findings. The driver returns a nonzero exit
code for an actionable finding or an incomplete check. Treat a missing report
or a report with `passed` other than true as a failed review.

The default readiness check waits for one visible `main`. Additional per-page
settings describe interactions. They do not suppress a selector.

- `tabs` discovers keyboard controls by fragment or `aria-controls`. Use
  `states: [{"trigger": "#open", "region": "#panel"}]` for explicit pairs.
  Each activation must reveal its target. The observer checks actual descendants
  and records additional defects that appear after activation.
- Each `responsive` pair identifies matching alternatives in document order.
  Select widths that exercise both. A hidden element requires a visible instance
  at the same structural position in the same document. For a native closed
  `details` alternative the driver opens its summary with Enter.
- `disclosures: [{"trigger":"details > summary","closed":".show","open":".back"}]`
  checks each native control before, during and after activation. For focus-driven
  overlays use `focus: [{"trigger":".hint","region":".tooltip"}]`.
- `object_text` counts exposed fields or text nodes containing `[object Object]`.
  A finding on arrival, on focus or in an activated tab fails the check. The report
  retains the component, count and phase. It omits the offending text.
- A horizontal scrollport must be focusable, have an accessible name and move
  in response to an arrow key. Page overflow, clipping and occlusion remain
  actionable. [The policy](../studio/analysis/entaxis-ui-static.spec) requires proof
  for every contributing element before accepting a component measurement.

`raw` counts component and rule pairs observed on arrival. `activated` counts
additional pairs. The sum equals `inactive + scroll + actionable`. Keep the
raw inspector failures and proved findings separate. A fourth CSS argument
reruns the same checks from fresh pages with the stylesheet applied throughout.
The comparison also rejects missing controls, shrinking hit areas and increased
reach or scrolling. Each sample includes `heightPx`, `scrollPx` and paired
`candidate` readings. The test only covers named pages, states and dimensions.

For private layout experiments, set top-level `preview: true`, run the first
command and open `entaxis-ui dev run --ui`. This saves local copies of the
selected pages, styles, fonts and images. Keep this directory private.
Use per-page `preview: false` on large documents to exclude them from Evolve
while retaining all browser measurements. **Evolve UI** measures static projections
at the recorded viewport sizes with scripts and animations disabled. In
**Review changes** choose a page, component and viewport to compare both PNGs and
the corresponding KPIs. **Discard** cancels the proposal. **Accept** writes
`entaxis.ui.css` only in the review project. Pass the file to the second command
to validate the proposal on the original pages, including activated states.
The source publisher owns any subsequent change. The static driver supports
fixed DOM structure and local assets. It does not check writes, dynamic node
replacement, arbitrary routes, or full accessibility conformance.

## Component measurements

The [portable inspector](../studio/analysis/entaxis-ui-observations.spec) consumes a
tree of logical pixel measurements and counts. Each component has a stable
key, parent and set of measures. The page key is `$`. For local static
pages an authored ID becomes `#id`. A declared `data-ui-path` takes
precedence. For a live browser capture the observer keeps public paths,
masks repeated record keys and assigns structural identities to anonymous
controls. Use public schema names for path segments.

The inspector calculates subtree totals for controls, small targets, hidden
content and controls outside the viewport. It also computes maximum reach.
Hidden content, clipping, covered targets and horizontal overflow above one
logical pixel fail checks by default. Deliberately inactive markup is counted
separately. A target reachable by scrolling contributes to reach. Make this
a hard failure by setting a limit. The web observer uses a center-point test
for fixed and sticky obstruction. It can miss partial coverage. Layout
inspection duration measures the observer, not component rendering.
A missing paint or ready time stays unavailable.

### Scalar display text

A shared rendering invariant requires `object_text` to be zero. Select a
display field such as `book.label` for text and keep `book.id` for identity.
Passing the whole book to a string property can expose `[object Object]`
even inside a longer message. Correct the binding at its source. Hiding
the element or dumping the record can conceal the error or expose data.

[Compose](../0-spec/entaxis-ui-compose.spec) supplies two operands for
dynamic data. `ui_nonempty_text(value)` preserves a nonblank string or yields
a missing value. Use that result in a guard before editing. For a display
caption use `ui_text_or(ui_field(ui_ref("book"), "name"), "Edit book")`.
When a service supplies either a code or a record, use a fallback between
two guarded operands. The [Books editor](../fixtures/composition.spec)
selects `category.code` and then `category`. It never guesses an identity.

Web controls reject structured labels, placeholders, status text and stale
optional choice values. A filter host can call
`bindFilterSelection(node, raw, label, clear)` before building selected chips.
The result preserves scalar keys including `0` and `false`. On malformed
input the binding exposes a recovery button and returns `null`. Only the user
can invoke the supplied Clear action.

The [Web observer](../runner/assets/observation.js) checks rendered text,
the document title, native choice captions, displayed form values, hints,
alternative text and accessible labels and descriptions. The receipt gives
each structural component a count. Only numbers leave the page for this
check. A component with multiple defective fields fails one limit. The
subtree and site totals count the defective fields. A new or larger failure
blocks an improvement on the affected component.

The observer examines the captured document at the instant of measurement.
Closed panels need their own open sample. Passwords, hidden form values,
machine keys and scripts are outside this check. Earlier geometry-only
samples show an unavailable check. Recapture them for text comparisons.

A publisher can return optional state fields alongside `files`. For example,
the following values supply a component measurement, impose a limit on it
and prohibit any offscreen controls in that component's subtree.

```spec
ui_measurements: {
    "#checkout": {pending_requests: 1},
},
ui_rules: [
    {
        key: "#checkout", name: "Requests", measure: "pending_requests",
        aggregate: "self", better: "lower", limit: 2,
    },
    {
        key: "#checkout", name: "Outside viewport", measure: "offscreen",
        aggregate: "sum", better: "lower", limit: 0,
    },
],
```

Use a nonnegative integer for each custom measurement. Intrinsic measures
are reserved. Choose `self`, `sum` or `max` for intrinsic observations and
`self` on a specific key for a publisher measurement. The latter requires
the key's value. Use `*` for all components. Choose `lower` or `higher`
and omit the inclusive limit to measure without testing. In the inspector
a trial rule stays on the selected page for the current model version.
Published rules also apply when approving the final Evolve UI proposal.

**Check all** evaluates the selected viewport or all available samples.
**Random walk** runs the portable Walk system with the displayed seed
and visit count. Each step stays on the same page or at the same viewport.
Revisits count towards the bound. Selecting a step opens the measured node.
This replays a finite observation set. It issues no browser actions.
**Compare layouts** measures a 44 pixel minimum control size on the same
trees. The comparison rejects lost visible controls, new invariant failures
and larger violations. It also rejects increases in undersized controls,
offscreen controls, reach distance, scrolling distance or scroll regions
at any matching component. The list of regressions shows the affected
keys and changed values. Select a regression to inspect the component. A trial leaves the source untouched.

For remote previews, pass the `observation` returned by `runArrival` in
each arrival to `publishReview`. The driver may receive a `disclosure`
with `trigger` and `region` selectors for a responsive drawer on a disposable
host. It opens the drawer, measures its actual controls, then closes it.
The rest of the page retains its normal measurements. The inspector labels
the expanded samples. The driver requires a stable set of controls.
`build/ui-tree` stores private, content-addressed samples. The dev UI
verifies the digest before interpreting each tree.


## KPI history

Open **Measurements**. The first complete check saves a local baseline
automatically. Select a page, viewport or component in the tree to change
the scope. **Metric** chooses the series and **Baseline** chooses the run.
**Recorded values** lists the time, revision and value behind each point.
The chart leaves gaps where a comparable measurement is missing.

For captured browser reviews, **Pending change sets** counts structural
field combinations without browser evidence. Lower is better. **Structural
change sets** shows the denominator. The [Coverage system](../studio/analysis/entaxis-ui-history.spec)
checks both totals and assigns them once per site, page and matching
component path. Repeated viewports do not multiply them. A different
command, path, field list or denominator makes these KPIs incomparable.
Simulation counts toward review coverage. It cannot certify production
storage or access. The initial reference is the first recorded value of
the selected KPI. Choosing a baseline explicitly keeps that reference.

**Pending autosave transitions** counts directed edits without a verified
browser receipt. **Autosave transitions** gives the total for the selected
forms. These counts apply to the site, page, form and individual field path.
They compare the same declared controls, bounds, read bindings, commands and
simulation status across both walks. A change to this scope starts a new
comparison. Reviews without this evidence have no value for either metric.

The [Trend system](../studio/analysis/entaxis-ui-history.spec) evaluates the signed
difference from the selected baseline. Lower and higher are preferences.
A neutral movement has no improvement verdict. Missing endpoints, a different
rule set, a change between captured and projected evidence or a different
site sample set cannot establish an improvement. Component comparisons use
the same logical route, dimensions, path, parent and element kind. Use
stable application component keys. A structural ordinal can refer to another
control after a reorder. A time delta alone cannot distinguish a code change
from environmental noise.

A saved run covers every page and viewport. A filtered check, a seeded
walk, a proposed layout or a session-only rule trial does not append a
point. Reopening the same captured review uses its original measurement.
Repeat the isolated review to observe a change. The build value belongs to
the dev process that first inspected that capture. The list shows up to
30 recent snapshots. Older snapshots remain in the project.

Each publishing system and scenario has a separate history. Changing the
test selection preserves that history. Two tabs measuring the same Core
event share one sample. The runner reads matching world scores and revision
metadata from Core's `/api/history`. The measures declared on each metaspec
supply their units and direction. Only measures with unit `files` and
direction `lower` enter the file counter. An unannotated total stays neutral.
The component metric names `violations`, `screen_ready_ms`, `load_ms`,
`first_paint_ms` and `projection_ms` belong to the inspector.

The rendering target writes a separate immutable snapshot
through Core's source store under `.entaxis-run/ui-history/v1/`. It records
numeric values and structural identifiers, with a compressed component
tree. This history belongs to the project directory and stays out of
published files. Preserve that directory across runs or retain the history
subdirectory when replacing a disposable review. Keep it private.
