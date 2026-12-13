# Scenario tools

Use `entaxis-ui dev --ui` in a project for live work. Use
`entaxis-ui test . --ui` for a private snapshot. Plain `test` still checks
only the publication scenario.

## Ownership

The [runner page](../runner/entaxis-ui-runner.spec) is an Entaxis application.
The [command](../runner.go) passes the selected system's scenario metadata to its
publisher. It keeps user files separate from the tool's HTML, JavaScript and CSS.
The [source selection](../runner_sources.go) follows the compiler's package
dependencies and part order. A starter selects its publisher. Projects with
`flow` and `journey` select those for the inspector. Use `--system package/System`
for a particular model or `--scenario name` for a starting selection.

The [launcher](../dev.go) starts the release's loopback server and stops it
on exit. The [live view](../runner/assets/dev.js) uses its versioned world
events and files. A worker runs the publication scenario for the new version.
Only the latest successful version replaces the page and scenario inputs.
Scenario names refresh on save. Restart after changing configuration, public
assets, scenario summaries or entry points such as a first theme file.
The page selector handles routes. The isolated development frame can run local
asset scripts. External services, authentication and arbitrary network requests
are outside this preview. Use an actual deployment for those checks.

The [offline inspector](../runner/assets/runner.js) loads the project's selected
source files and interpreter on the first run. Each simulation uses a fresh
WebAssembly instance. It reports the interpreter's verdict, so an expected
refusal can pass. Previous and Next inspect a recorded run. The browser uses
the scenario's declared parameters. Named trace simulation in the bundled
interpreter ignores parameter overrides, so this command rejects `--param`.
The [page preview](../runner/assets/preview.js) loads on demand for publications
and keeps script execution off in an offline snapshot.

## What the numbers mean

- Runner load ends at the browser load event. Interpreter time includes loading
  the project payload on the first offline run. Simulation includes checking
  that model and collecting a trace. Trace render samples the DOM update through
  the following animation frame.
- Preview load starts when the isolated HTML frame is created. The second sample
  includes the next opportunity to paint. Neither establishes application startup
  cost on a real network. Browser scheduling and background tabs affect timings.
- Final measures are the model's own values. For example, the
  [profile](../examples/form/entaxis-ui-form.spec) counts two decisions on retry.
- Explore calls the Entaxis explorer for each depth. The chart shows reached
  states at each bound. Only the final call requests additional random walks.
  The interpreter returns aggregate counts and a counterexample on failure.
  Bounded results apply to the model's inputs and declared invariants.
- The main server's KPI timeline tracks package changes and shows scored mutation
  proposals when available. It leaves edits for review. A mutation audit is a
  separate experiment with intentionally changed code.

## Tunable layouts and components

The [form publisher](../examples/form/entaxis-ui-form-site.spec) declares
`layout_gap` and `control_height` as system parameters. It passes the gap to the
theme and uses `form_control_height` for the kit's fields and actions. Its
`reserved_px` KPI counts five spaces and two rows of controls. It measures the
minimum requested allocation. Text, wrapping and theme rules affect the rendered
height independently.

For another publisher, give the tunable parameters literal non-negative `Int`
defaults in one project-root specification. Bind them to the components or layout.
Declare a numeric `measure` and an `objective` on your publication scenario.
Minimize or maximize the measure directly. Set `vary` to the allowed choices and
`subject_to` to the hard constraints. Set the state's `ui_search` string to the
objective name. This opts the publisher into development searches. Set
`ui_target` to an element ID such as `editor` to open the comparison on that
component. Leave it out to start with the full page.

The [search panel](../runner/assets/tuning.js) calls the Entaxis optimizer.
It uses compiler source spans to change defaults in memory. A proposal must
improve the score, reproduce it after rebuilding and pass the publisher and
selected scenario suites. The browser checks the selected static page at
390, 768 and 1280 px, including horizontal overflow and 44 px form targets.
It reports body height at each width. Scripts stay off in these comparisons.
The browser rasterizes each static document at one CSS pixel per image pixel.
**Screenshot** selects the page or an ID visible in both versions. **Width**
switches both images together. Each image links to its PNG. These captures
exclude live user input, script-driven state and external resources.
The optimizer ranks by the declared measure. A smaller allocation alone cannot
establish that a person will finish the task sooner.

Only **Accept** submits an edit. The Entaxis store compares the digest of the
reviewed file before writing. A successful reload confirms the saved text.
**Undo** uses the accepted text as its own base. Editing elsewhere or closing
the page can end that opportunity. Review accepted changes in version control.

## Layout checks

A page owns route-wide rules such as no horizontal scrolling. A component owns
rules about its required actions, text and child boxes. A view is the current
projection of state. Screen size, scale and input mode are test inputs.
A scroll region can opt into a specific axis. A closed disclosure can hide its
body while its control must remain reachable.

The live grid regression in [the website suite](../website/review.mjs) freezes a
card movement and changes the viewport to 257 px. It checks both the document
width and every card against its own grid. The page can fit while a card crosses
a grid edge. A useful replay retains the screen sizes, action, animation phase,
build and seed. General browser walks and edits beyond the named defaults
remain separate from the layout search.
