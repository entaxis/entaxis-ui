# Fitting a labelled graph

[entaxis-ui-graph](../0-spec/entaxis-ui-graph.spec) lays out a rectangular grid of circular
nodes and directed arcs. The application owns the graph, cell assignments, text and edge
identities. The target measures text, reports the frame's inner width and draws the result.
The portable package uses logical units and has no target imports.

## Projection

```spec
use entaxis-ui-graph;

/// Recompute when the panel changes width, retaining each node's cell.
fn diagram(width: Int) -> entaxis-ui-graph::GraphFit {
    graph_fit({
        width: width,
        columns: 4,
        rows: 3,
        node: {width: 26, height: 14},
        column: {width: 14, height: 14},
        row: {width: 14, height: 14},
    })
}
```

Pass the width inside parent padding and borders, before the graph's own inset. Include
empty labelled cells in the axis counts. Each label box is the maximum measured width and
height in its group, rounded up. The example uses the defaults. Supply zero by zero for an
absent group. Remeasure after a font, text scale, language or content change.

- `default` preserves the full frame. `fit` adjusts spacing to the offer. Use
  `layout.width` and `layout.height` for the drawing and `layout.inset` on each side.
  `room` is the leftover width.
- `scroll` returns the smallest readable drawing and negative `room`. Provide a named,
  keyboard-accessible scroll region or an equivalent textual view. Count the deficit as
  overflow in any layout audit.
- `unsupported` has no layout. `invalid-extent` covers nonpositive dimensions,
  `invalid-label` covers negative or partially empty boxes, and `pitch-limit` means the
  supplied labels need a horizontal pitch above 112. Defer a missing width measurement.
  Use the textual view when the profile cannot draw the data.

Use `graph_center(layout, column, row)` for a zero-based cell. Centre the top tick at
`(center.x, layout.column_y)` and the left tick at `(layout.row_x, center.y)`. The renderer
positions text baselines relative to those centres.

`graph_arrow(layout, {column: 0, row: 0}, {column: 1, row: 0})` returns the start, control
and end points of a quadratic curve. Reverse directions have opposite offsets. Short shafts
use the smaller bend, marker and highlighted stroke. A marker size is a multiple of the
stroke. Check for null on out-of-grid cells or a self-loop. Loops, routing around intervening
nodes and separation of parallel edges require another routing policy. `clearance` measures
the shortest axial span between neighbouring circles after reserving the end gap. A single
node has no neighbour and reports zero.

## Reproduce the search

```sh
entaxis-systems -w 0-spec/entaxis-ui-graph.spec --no-stdlib test --full
entaxis-systems -w 0-spec/entaxis-ui-graph.spec --no-stdlib optimize entaxis-ui-graph/GraphSearch readable --param width=278
```

Core evaluates 29 horizontal pitches, four insets and three left margins. A candidate must
fit the frame, preserve measured labels and leave at least 17 units of shaft where neighbours
exist. The objective maximizes pitch, preferring the full frame when available. Remaining
ties prefer larger insets and then more spare room. The nominal left margin adds zero, four
or eight units to the minimum required by the labels.

For each layout, `graph_fit` solves the pitch and inset bounds directly. A resize requires
no search loop. Compare `best.measures.selected` from this calculation with
`best.measures.rank` from Core's grid. The ranks uniquely identify the winning parameters.
An infeasible search returns a null `best` and a selected rank of −1.

On Core 0.7.0 and 0.7.1, the 4 × 3 default fixture produced the same results at each offer.

| Inner width | Feasible of 348 | Pitch | Inset | Left | Room | Clearance |
|---:|---:|---:|---:|---:|---:|---:|
| 277 | 0 | 62 | 4 | 56 | −1 | 17 |
| 278 | 1 | 62 | 4 | 56 | 0 | 17 |
| 333 | 84 | 80 | 4 | 56 | 1 | 35 |
| 348 | 116 | 84 | 4 | 56 | 4 | 39 |
| 495 | 311 | 112 | 16 | 56 | 43 | 47 |
| 496 | 312 | 112 | 16 | 64 | 0 | 47 |

The 277 row reports the scrolling fallback. Both versions also agreed on a single column,
17 columns and the enlarged boxes in `measured-labels`. The resize model explores seven
offers, including zero, across 56 transitions. These checks cover arithmetic and state
changes. Rendered visibility, focus and font metrics need independent target evidence.
