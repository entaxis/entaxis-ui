# Portable layout profile

The layout library has no catalog or browser dependency. A web or native target supplies intrinsic measurements. An observation from a platform is separate from the solver's numerical prediction.

## Apply layout to an instance

1. Project a checked component with `eui_project`. Keep the previous tree if projection reports a finding.
2. Select a layout instance by its complete `path`. Pass the tree, path and a `Placement` to `eui_place_group`. The placement holds allocated dimensions, resolved length tokens, pre-layout inline offers by ancestor, and measured child sizes by path.
3. For each nested layout group, pass its allocated frame dimensions into another placement. Preserve the instance path when changing the offered extent. Omitted branches contribute no child or gap.
4. Retain each finding and attach its path to the component's source map. An unresolved size or invalid request has no drawable result. A deficit retains all reservations and reports the shortfall. `eui_layout_node` returns no fragment when a required action would be clipped.
5. For a renderer with typed inputs, call `eui_layout` directly with a `Layout` and an ordered list of `Child` records. A platform can request the necessary text measurement by passing its cached width-height pairs. An uncached width produces UI105 with the requested width. Supply the actual resulting height and lay out again.

A child's `width` or `height` in the projected style map may be a number written as a string, a length token, or one of `hug`, `fixed`, `fraction`, `fill`. The corresponding `width_value` or `height_value` holds the fixed size, fraction or weight. Use `width_min`, `width_max`, `height_min`, `height_max` for constraints. Omitted requests mean Hug, an omitted weight means one.

A responsive entry couples an inclusive minimum or maximum offered width to a layout override. Predicates use a named ancestor or the viewport. The final declaration must be unconditional. A malformed list or a dependence on the group being measured produces UI103. The solver limits a sibling group to 1024 children. It supports horizontal writing, logical placement in both directions, and a single scroll axis named `width` or `height`. The web renderer paints at a declared scale, rounding shared edges together. The static gallery renders the measured examples at scale one.

## Verify

From the repository root, set `ENTAXIS_HOME` to the unpacked [Entaxis 0.7.0 release](../README.md).
Run the analytic checks and render the [gallery](../targets/layout/entaxis-layout-gallery.spec).

```sh
layout_systems() {
  "$ENTAXIS_HOME/bin/entaxis-systems" -w 0-spec -w fixtures/layout -w targets/layout \
    --closure entaxis-layout-gallery --closure entaxis-placement-cases \
    --closure entaxis-layout-edges "$@"
}
mkdir -p build/layout/site
layout_systems check
layout_systems test --full
layout_systems query 'package entaxis-layout-gallery | select layout_gallery()' \
  --lines > build/layout/site/index.html
layout_systems query 'package entaxis-layout-gallery | select layout_gallery_style()' \
  --lines > build/layout/site/layout.css
```

Open `build/layout/site/index.html` to inspect the diagrams. The two 1000-unit examples deliberately scroll on narrow screens. L03 retains the fixed request and gaps, reports a deficit of 20, and leaves both flexible children at zero width. L04 rejects a cyclic dependency before rendering. The analytic suite checks the tutorial's projected chapter at 479, 480 and 481 logical units, plus keyed repeats, optional branches, measurement and invalid requests.

The [browser comparison](../targets/layout/vendors/entaxis-layout-browser.spec) used the pinned catalog's CDP driver and the browser version it declares. The driver starts a loopback server and a confined browser. It captures layout and paint order with DOMSnapshot. It sends no page evaluation code. The comparison uses hand-specified edges from the [fixtures](../fixtures/layout/), with a tolerance of one physical pixel per edge.

The reviewed run wrote a line per browser configuration to `build/layout/evidence.jsonl` and four PNG files beside it. The [reviewed observations](layout.jsonl) record IDs, source and build digests, browser version, viewport, expected and measured edges, and screenshot digests. Each artifact path names the original shot inside the driver's run directory. The copied PNG has the same basename and digest. The run also verified the hashes of the HTML and CSS files served.

## Recorded results

- The analytic suite passed 59 examples, including L01–L04. Building twice produced identical HTML and CSS.
- The driver passed four simulated scenarios. Six further examples test the comparison itself, including missing geometry, tied or reversed paint order and error just beyond one pixel.
- Chromium 156.0.8078.80 on Linux x86_64 passed all 24 diagram comparisons. The runs used 375 × 1320 and 1280 × 1000 viewports in light and dark modes. No page scrolled horizontally. L04 has no target geometry because the solver rejected the cycle.

The browser extension adds one operation, `inspect`. Running `derive-suite entaxis-layout-browser/Browser --scenario geometry` found its accepted and refused cases over two states. Its 57 unreached targets belong to the inherited CDP driver. Mutation testing killed 34 of 95 mutants. All 61 survivors belong to the inherited driver. Exploring just `inspect` from the disconnected initial state leaves the invariant verdict unknown. The simulated driver checks the event protocol only. Browser conformance uses the live observations above.
