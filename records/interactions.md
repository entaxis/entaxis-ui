# From UI declarations to browser checks

`entaxis-ui dev <project>` shows the component library, declared scenarios and
the most recent private review when one exists. A publisher gets a clean build
measurement on startup. It includes launching the build command, compiling
and writing assets into an empty directory. It excludes fetching dependencies,
clearing operating system caches and starting external services.
[The runner](../runner/entaxis-ui-runner.spec) gives this measure a lower
direction. Warm preview timings are separate.

## Where the behavior lives

| Owner | Responsibility |
| --- | --- |
| Application | Screens, business rules, domain components, representative inputs, disposable session and independent expected results |
| Core | Validate, run examples, check invariants, explore, derive scenarios, score and test mutants |
| Entaxis UI | Discover controls and use sites, project the model into interactions, measure and report coverage |
| Web target | Locate controls, drive a browser and check requests and visible results |
| Service | Enforce authorization, identity, validation, uniqueness and persistence |

[Surface](../spec/entaxis-ui-surface.spec) describes an application with an
ordered component graph. An app can instead use the catalog's `browser-app`
screens directly. [Journeys](../runner/entaxis-ui-journeys.spec) reads either
a published route manifest or a resolved `bapp_model`. No second screen
declaration is necessary. A static JSX site uses the component declarations
that Core already knows.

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
submission use `partial: false` and one field per entry. A field supplies
`max`, `message` and `samples` with `initial`, `change`, `canonical` and optional
`invalid` and `conflict`. Keep the expected stored value independent from
the normalizer. Only `change` and `canonical` participate in this inline check.
Use `public_inputs` to omit the test samples from any browser payload.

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

- Omit `rows` for a bare list or map. Use `rows` for a named collection.
- For a map, `key` names the form field represented by the map key.
  `fields` maps remaining form field names to row properties.
- The inline adapter currently handles sampled string entries and literal
  route arguments. Unselected operations stay pending. Set
  `ENTAXIS_REQUIRE_COMPLETE=1` to fail on pending operations.
- The driver never visits external links automatically. A visible control
  alone does not establish an expected business result.

## Partial updates

[edit_inventory](../runner/entaxis-ui-edits.spec) counts the possible subsets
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

The row adapter supports a partial PUT or PATCH, an owner read, and a
dialog with declared paths and labelled fields. It checks focus and draft
retention, request count, target, payload, rejection reason, stable identity,
saved values and restoration. The owner supplies a synthetic record and
authorized setup and readback operations. A completed graph does not cover
arbitrary input strings, all event orders or an entire application.

## Evidence and optimization

`publishReview` writes `build/ui-review.json` atomically. It checks the source
manifest recorded before derivation. The inspector compares the current
set of project specifications and their contents, marks changed inputs and
separates pending change sets from executed browser cases. Reload after a
new review. Keep build files private. The source hash excludes the deployed
service, external assets and dependencies. Verify those separately.

An application can supply a Core score with lower-directed `runtime` and
`total` file counts. Its metaspec owns source roots and generated-file
exclusions. [Spacing](../runner/entaxis-ui-spacing.spec) compares a Core grid
search and an adjacent hill climb using the same measurements. Clipping,
overflow, visibility, control size and reach constrain the results.
The comparison leaves application files unchanged.
