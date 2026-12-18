# Derive keyboard checks from a publication

## Verify a change in Studio

The [UI add-on](../README.md#build-a-page) includes `entaxis-ui-browser`. For local browser
checks install Node.js 22 or newer and the optional tools below. They stay in the
development environment. The published application needs none of them.
Run these commands from a trusted project with the add-on's `bin` on PATH.

```sh
tools="$ENTAXIS_HOME/entaxis-ui/browser"
npm install --prefix "$tools" --no-save --ignore-scripts playwright@1.65.0
"$tools/node_modules/.bin/playwright" install chromium-headless-shell
entaxis-ui dev . --ui
```

For a source build, [build the CLI](../DEVELOPMENT.md), link
`targets/web/static-review.mjs` as `entaxis-ui-browser` beside the CLI and
set `NODE_PATH` to the directory containing the Playwright package.

1. Select **Run keyboard checks** under **Browser evidence**. Inspect the
   keyboard checks, coverage gaps and source locations for each page and size.
   **Source** opens the component that declares the node. **Container** opens
   the nearest declared ancestor of a control added by a renderer. These links
   use unique IDs from the published page. A container link adds no extra
   component instance to the library.
2. Select **Evolve UI** and review the proposed stylesheet diff. The search
   first measures static projections. **Verify change** publishes both versions
   to fresh private directories and replays their keyboard checks with scripts on.
   The fourth width, 320 px, stays outside the spacing search.
3. Compare body height, scrolling, arrival, load and first paint. Timings are
   individual observations and can vary between runs. Viewport image hashes
   indicate changed pixels. The detailed component images show static projections.
4. A proposal must shorten the rendered content or reduce scrolling somewhere
   without increasing either at another size. Lost checks, worse focus or reach,
   an unresolved finding and affected controls without witnesses block approval.
   **Retry without edits** keeps rejected pages unchanged. Every page runs again.
5. **Accept** compares a fresh digest of the publication, checks the file's
   original bytes and writes through the Entaxis store. Studio then rebuilds the
   saved project and requires the digest of the verified candidate. Chromium
   replayed those bytes in **Verify change**.
   **Undo** restores the original if the reviewed edit is still present.

The [observer](../3-web/entaxis-ui-browser.spec) uses the local Core queue.
Keep the project and job log private. Browser requests are restricted to the
built files. A required service, an unavailable observer or a failed build keeps
approval locked. A static review can only save a draft in its own directory.

On [Try it](https://entaxis.github.io/entaxis-ui/try.html), **Browser evidence**
comes from the documentation build. Studio checks the source archive, stylesheet
and published assets before showing the result and before manual replay. A
manual replay or a change in the tab cannot certify a new version.

## Check a directory

Run the [static reviewer](../targets/web/static-review.mjs) on a local directory
containing only the files of the publication. Use Node 22 or newer and Playwright
with Chromium. The driver uses the bundled Entaxis interpreter. Each run needs
a new private output directory.

```sh
node targets/web/static-review.mjs auto public review
node targets/web/static-review.mjs auto public comparison candidate.css
```

`auto` visits regular `.html` files in path order, skipping hidden trees and
symbolic links. Each page needs a single visible `main` by default. The four
viewports are 320 × 720, 390 × 844, 768 × 1024 and 1280 × 800 CSS pixels.
Replace `auto` with a JSON plan to choose specific pages, dimensions or both.
For example, save this as `review.json`.

```json
{
  "derive": true,
  "pages": [{"name": "guide", "path": "/guide/index.html"}],
  "viewports": ["390x844", "1280x800"]
}
```

```sh
node targets/web/static-review.mjs review.json public selected
```

The [explicit settings](interactions.md#static-publications) still apply alongside
`derive`. In particular, proving that two responsive layouts are alternatives
requires explicit pairing. A control hidden by a media query can still be a defect.

## What runs

For each page and size, the browser resolves local references into structural
positions. [Review](../studio/analysis/entaxis-ui-static.spec) uses the facts at
each position to derive one keyboard check or record an unsupported site.
The host runs checks in pairs and records them in plan order. Each check starts
at a fresh arrival in its own browser context and requires the same document structure.

- A closed native `details` opens from its first `summary` and closes again.
  A summary can also control a separate navigation panel through `aria-controls`.
  A hidden wide-screen trigger requires the matching narrow-screen interaction.
- A native radio tab group uses arrow keys. The driver checks the selected
  input and the visible panel after every key, including wrapping.
- A `button type="button"` with `aria-expanded="false"` and one
  `aria-controls` target must expand, expose its target and collapse again.
- A same-document fragment link activates its destination. A tab uses this
  binding or a `button type="button"` and one `aria-controls` target.
  When declared, `aria-selected` must reflect activation.
- A control with `aria-describedby` pointing to one `role="tooltip"` must
  reveal that tooltip on focus.
- For a group of labelled radio buttons with no panels, the driver moves
  with the arrow keys and returns to the initial selection. Checking the
  initially selected option requires a full cycle through the group.
- A single select with two or more enabled options changes selection and
  returns. A valid number input with explicit bounds takes a step and
  reverses it. A writable textarea receives a space followed by Backspace.
  The driver checks the value and keyboard focus after rendering settles.
  These edits apply only outside forms, including external form associations.

Checks focus the trigger directly and send Enter for activations. A disclosure
closes with Enter when focus remains on the trigger or with Escape when focus
moves into the panel. Its original visibility and trigger focus must return.
The driver checks again after closure. A disclosure can mark its panel
or a descendant `aria-busy="true"` while loading text. The check waits for
that signal to clear, then inspects the new content. The original elements
must remain in order. New controls, new component identities and changes to
the element list outside that panel stop the review. Each observation covers
the trigger, its bound region and document overflow. A newly hidden, clipped,
covered or malformed label remains a failure. A horizontal scrollport must
demonstrate keyboard scrolling. A candidate stylesheet runs against fresh
arrivals and activations. The comparison rejects missing witnesses and impaired
controls, including a target that shrinks only after opening a disclosure.

## Local actions

The browser cannot infer a button's intended effect from its label. For a
local, read-only action, use a `button` with `type="button"`, `data-ui-action`
and one unambiguous `aria-controls` reference. Keep it outside forms. The
[search example](../website/entaxis-ui-site/climb.spec) and
[editor](../website/entaxis-ui-site/playground.spec) use the same bindings
as any other publication. The runner sends Enter and checks the resulting
state in a fresh, offline context.

| Action | Target and required result |
| --- | --- |
| `advance` | A containing region with an integer `data-turn` advances exactly one turn. |
| `play` | In the same kind of region, `aria-pressed` switches from false to true and the turn advances. A second Enter pauses. The turn must stay fixed through the pause observation. |
| `restart` | The region has one bound Advance button. The driver advances first, then restarts and checks the starting turn. |
| `refresh` | A containing region starts in `data-state="ready"`, goes busy, updates its output and returns to ready. |
| `reset` | A local textarea receives a space. Reset must restore its original text. |
| `download` | A single local Blob download must match the bound textarea's UTF-8 bytes. The browser removes the temporary download. |

Set `aria-busy="false"` on the containing region at rest. Mark pending
work busy until the rendered result is ready. A region can mark a list
or syntax highlighter with `data-ui-output="true"` to replace anonymous
text runs during an action. Its root, the other elements and every control
keep their identity. Adding controls or replacing addressable nodes fails
the review. The evidence omits field values, file names and file contents.

## Reading the result

In **Measurements**, open a page and **Interaction checks**. Select a step to
inspect its control in the recorded component tree. The step stores a zero-based
component index and document position. Neither requires application labels or
input values. **Actionable** counts unresolved findings by measure.

`build/static-review.json` includes the gate verdict and per-sample
`exploration`. Studio receives the same rows in
`build/ui-review.json` under `staticReview.exploration` and the verdict in
`staticReview.passed`. For a candidate, `candidateExploration` describes
its independent run. A step
records a gesture kind, the ordinal of its trigger in document order and
the number of violations. The ordinal starts at zero for the body.
The exploration data includes no labels, application IDs, selectors, field
values or fragment URLs. Use non-sensitive page names. Private preview
(`preview: true`) saves original page content separately.

- `planned` counts eligible gestures. Each page and size runs at most 64.
  Truncation fails the gate. `checked` includes attempts that found defects.
- `failed` counts gestures with a failed action or a new or worse finding.
  The original arrival findings remain separate and can still fail the run.
- `unsupported` counts available controls outside these bindings. This can
  include submit controls, unbound actions and ambiguous references. Ordinary
  links to other pages stay outside the activation inventory. Their presentation
  is still compared. A change to an unsupported control's styling, dimensions
  or reach blocks a paired run. Moving up alone is allowed when all other
  checks hold. Unchanged unsupported controls remain coverage gaps.

The driver serves local GET requests in an offline context. Only inspect
trusted publications. Their scripts still run. The scope is one bounded
check per eligible control from arrival. Arbitrary DOM replacement,
forms, writes, longer action sequences and keyboard traversal order need
separate evidence. For a finite application model use the
[Core graph and screen replays](interactions.md#one-screen-on-web-and-headless).
