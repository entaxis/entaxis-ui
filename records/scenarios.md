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
build and seed. General browser walks and applying a proposed source change
with a verified rollback are future work.
