# Derive keyboard checks from a publication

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
- A `button type="button"` with `aria-expanded="false"` and one
  `aria-controls` target must expand, expose its target and collapse again.
- A same-document fragment link activates its destination. A tab uses this
  binding or a `button type="button"` and one `aria-controls` target.
  When declared, `aria-selected` must reflect activation.
- A control with `aria-describedby` pointing to one `role="tooltip"` must
  reveal that tooltip on focus.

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
  include submit controls, inputs, downloads and ambiguous references. Ordinary
  links to other pages are outside the interaction inventory. A passing result
  covers the selected checks. It does not certify unsupported controls.

The driver serves local GET requests in an offline context. Only inspect
trusted publications. Their scripts still run. The scope is one gesture from
arrival, with restoration for disclosures. Dynamic node replacement, arbitrary
forms, writes, nested action sequences and keyboard traversal order need
separate evidence. For a finite application model use the
[Core graph and screen replays](interactions.md#one-screen-on-web-and-headless).
