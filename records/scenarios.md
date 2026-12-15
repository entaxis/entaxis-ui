# Scenario tools

Use `entaxis-ui dev --ui` in a project for live work. Use
`entaxis-ui test . --ui` for a private snapshot. Plain `test` still checks
only the publication scenario.

## Ownership

The [runner page](../studio/web/entaxis-ui-runner.spec) is an Entaxis application.
The [command](../runner.go) passes the selected system's scenario metadata to its
publisher. It keeps user files separate from the tool's HTML, JavaScript and CSS.
[Studio discovery](../studio/analysis/entaxis-ui-discovery.spec) selects the initial
scenario and follows the compiler's package dependencies and part order.
The [file host](../runner_sources.go) checks the selected roots and rejects symbolic
links before it reads sources. The [packer](../studio/web/entaxis-ui-offline.spec)
separates public playground sources from private Studio policies.
A starter selects its publisher. Projects with
`flow` and `journey` select those for the inspector. Use `--system package/System`
for a particular model or `--scenario name` for a starting selection.

The [launcher](../dev.go) starts the release's loopback server and stops it
on exit. The [live view](../runner/assets/dev.js) uses its versioned world
events and files. A worker runs the publication scenario for the new version.
Only the latest successful version replaces the page and scenario inputs.
Scenario names refresh on save. Restart after changing configuration, public
assets, scenario summaries or entry points such as a first theme file.
The page selector handles routes. The isolated development frame can run local
asset scripts. To inspect an already running application, set `preview` in
`entaxis.ui.json` to a separate loopback HTTP or HTTPS origin and starting path.
This embeds that server in its own frame. Its login, publishing and reload
behavior belong to that server. Layout editing applies to local publications.
See [interaction checks](interactions.md) for private browser evidence.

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

## Tunable layouts and components

**Evolve UI** works on an ordinary publication. No search declaration or
selection is required. Each page loads in an isolated frame. Layout time
covers the forced reflow after setting its width and height. In browsers with
Element Timing the live preview also records the first presentation of
eligible text and images. That timestamp cannot isolate a component's CPU time.

A component is identified by its published page and element ID. A native
`id` appears as `#name`. A portable `data-eui-id` on an element without a
native ID appears as `@name`. Duplicate identities fail the search. Its default KPI
is its border box height plus positive top and bottom margins, rounded to CSS
pixels and summed over the visible samples. Margins can collapse and children
can sit inside parents, so adding every component score would overcount space.
The page total uses body heights measured separately. Inactive controls have
no score at widths where they do not render.

The [browser adapter](../runner/assets/evolve.js) finds adjustable vertical
margins, gaps, minimum heights and padding in matching style rules. It keeps
media queries and scopes edits to each page and ID. Components without a
supported length retain their styles and still participate in the checks.
The [Entaxis search](../studio/analysis/entaxis-ui-evolve.spec) supplies six choices
including the baseline. Each pass measures all instances together at 390 × 844,
768 × 1024 and 1280 × 800. A [static review](exploration.md) uses its own
recorded viewports instead. Each instance gets its own winning choice. Shared
passes avoid rendering the site separately for each component. They also mean
that a change in a parent can influence a child's trial.

The browser measures the combined proposal again. A new overflow, clipped
element, scroll region, small control, lost element or increase in height
at any width disqualifies it. Automatic spacing changes must preserve each
measured control's width and height, rounded to CSS pixels. A control's reach
is the scroll distance needed to bring its bottom edge into view from the top.
No control may require more scrolling. A proposal must reduce the footprint
of at least one component. The [website comparison](website-study.md) checks
the result on live pages in light and dark modes.
The report shows the measured combined result. **Accept** writes the reviewed
stylesheet to `entaxis.ui.css`. The web build and render commands link it on
every page. Native layouts keep their original parameters.

### Optional publisher objective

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
objective name. This adds another search button. Set
`ui_target` to an element ID such as `editor` to open the comparison on that
component. Leave it out to start with the full page.

The [search panel](../runner/assets/tuning.js) calls the Entaxis optimizer.
It uses compiler source spans to change defaults in memory. A proposal must
improve the score, reproduce it after rebuilding and pass the publisher and
selected scenario suites. The browser checks all published static pages at
390, 768 and 1280 px, including horizontal overflow and 44 px form targets.
It reports body height at each width. Scripts stay off in these comparisons.
The browser captures components at one CSS pixel per image pixel and scales
captures taller or wider than 16,000 px to fit the canvas.
In **Review changes**, **Page** and **Component** select the full page or
an ID visible in both versions. **Viewport** switches both images and their
measurements together. Each image links to its PNG. The [Inspector](../studio/analysis/entaxis-ui-observations.spec)
pairs readings by key on the same trees that it checked for regressions.
Height and vertical scrolling describe the selected box. Maximum reach,
controls, small targets and violations cover its subtree. A nonzero count
can persist when a proposal introduces no further violations. **Discard**
restores the preview without a write. These captures
exclude live user input, script-driven state and external resources.
The named optimizer ranks by the declared measure. Its authored ranges can
change control sizes within the form's declared limits and the target checks. A smaller allocation alone cannot
establish that a person will finish the task sooner.

Use [Verify change](exploration.md#verify-a-change-in-studio) to build the
proposed parameter values through the CLI and replay the real pages. The
profile model can rank a candidate while the unavailable profile API blocks
the offline browser check. The [reading list](../fixtures/optimization.spec)
exercises a complete local edit with a keyboard disclosure and a numeric inset.

Only **Accept** submits an edit. The Entaxis store compares the digest of the
reviewed file before writing. Studio checks both the saved source and the
resulting publication against the proposal and runs the browser checks again.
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
build and seed. General browser walks remain separate from this static layout search.
