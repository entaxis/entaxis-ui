# ui-layout

Layout, placement, fitting and graph layout of entaxis-ui as a Rust library
that cir-read-rust reads into cir/1 (org decision adr-0040). It ports the 0.6.x
Entaxis packages one to one: every function and record keeps its 0.6.x name.
One module goes beyond 0.6.x: `diagram`, the layout of a state machine's
graph with self-loops and edge labels ([below](#beyond-06x-the-diagram-of-a-state-machine-3)).
The crate has no dependencies.

## Reading rules

`task layout:cir` reads the library (not its tests) with `cir-read-rust` into
`build/layout-cir` and fails on every function the reader refuses, naming its
position, code and reason; `check:build` runs it. The reader is cir's Rust
front-end at the revision `CIR_REV` of `Layout.yml`, which `task layout:cir:tools`
installs into `build/cir` with cir itself; no cir on `PATH` is read.

The crate stays inside what cir `docs/cir.md` §6.4 reads:

- Int is `i64`, Number is `f64` (binary64, as entaxis:systems/1 computes).
- An optional `T?` is a record `Opt<T>` with `present` and `value`, named by
  cir/1 §0.7 (`OptNum`, `OptStr`, `OptSize`, `OptListOfNum`). An absent value
  holds the zero of `T`. `opt::some_*`, `opt::no_*` and `opt::default_*` build
  and read them.
- Maps are `BTreeMap<String, _>`, read by a loop over their entries
  (`opt::lookup_num`, `opt::lookup_str`).
- Loops, not iterator adapters or closures. No `char`, no `Option`, no
  library call that cir/1 has no node for.
- `num` builds `floor`, `ceil`, `round`, `sqrt`, `min`, `max`, `abs` and `sum`
  from `+ - * /`, comparisons and `as`. `text` builds `lower`, `trim` and
  `parse_number` from slices at character boundaries and comparisons;
  `decimal` rounds decimals with big integers of 32-bit limbs in `i64`; `case`
  holds the lower-case tables as texts of fixed-width entries, searched by
  comparing texts.
- A function whose 0.6.x original gives an unknown value (null) for some
  input returns an `Opt` record, absent there. One whose original stops with
  an error returns a `Checked` record whose `error` holds 0.6.x's message
  (`eui_snap(): division by zero`), empty otherwise.
- Int arithmetic is exact within 64 bits (org decision P-L2): `int` checks
  every step with comparisons, and a step that would leave `i64` is refused
  with an error naming the function, the operation and its operands
  (`graph_limits(): Int overflow in 3037000500 * 3037000500`), each caller
  prefixing its own name. Nothing wraps or panics.
- Lists that run in parallel (one entry per child or demand) and differ in
  length are refused with an error naming the function and the two lengths
  (org decision P-L3): `eui_place_layout(): 3 children, 2 axis entries`.
- A parameter named `box` is `box_`, as cir/1 §0.7 renames reserved words.

## Functions

Each row maps one 0.6.x function to its Rust function. Source paths are
relative to the repository root.

### entaxis-ui-layout (26)

| 0.6.x function | 0.6.x source | Rust function |
|---|---|---|
| `eui_variant` | `0-spec/entaxis-ui-layout.spec:92` | `layout::eui_variant` |
| `eui_variant_valid` | `0-spec/entaxis-ui-layout.spec:145` | `layout::eui_variant_valid` |
| `eui_matches_offer` | `0-spec/entaxis-ui-layout.spec:160` | `layout::eui_matches_offer` |
| `eui_demand` | `0-spec/entaxis-ui-layout/allocation.spec:25` | `layout::eui_demand` |
| `eui_clamp` | `0-spec/entaxis-ui-layout/allocation.spec:30` | `layout::eui_clamp` |
| `eui_reserve` | `0-spec/entaxis-ui-layout/allocation.spec:36` | `layout::eui_reserve` |
| `eui_weight` | `0-spec/entaxis-ui-layout/allocation.spec:53` | `layout::eui_weight` |
| `eui_redistribute` | `0-spec/entaxis-ui-layout/allocation.spec:58` | `layout::eui_redistribute` |
| `eui_offset` | `0-spec/entaxis-ui-layout/allocation.spec:74` | `layout::eui_offset` |
| `eui_positions` | `0-spec/entaxis-ui-layout/allocation.spec:79` | `layout::eui_positions` |
| `eui_deficit` | `0-spec/entaxis-ui-layout/allocation.spec:92` | `layout::eui_deficit` |
| `eui_unresolved` | `0-spec/entaxis-ui-layout/allocation.spec:113` | `layout::eui_unresolved` |
| `eui_linear` | `0-spec/entaxis-ui-layout/allocation.spec:131` | `layout::eui_linear` |
| `eui_intrinsic` | `0-spec/entaxis-ui-layout/allocation.spec:158` | `layout::eui_intrinsic` |
| `eui_shared` | `0-spec/entaxis-ui-layout/allocation.spec:167` | `layout::eui_shared` |
| `eui_axis` | `0-spec/entaxis-ui-layout/allocation.spec:184` | `layout::eui_axis` |
| `eui_size_valid` | `0-spec/entaxis-ui-layout/placement.spec:4` | `layout::eui_size_valid` |
| `eui_child_valid` | `0-spec/entaxis-ui-layout/placement.spec:23` | `layout::eui_child_valid` |
| `eui_box_problems` | `0-spec/entaxis-ui-layout/placement.spec:33` | `layout::eui_box_problems` |
| `eui_measured_height` | `0-spec/entaxis-ui-layout/placement.spec:86` | `layout::eui_measured_height` |
| `eui_frame` | `0-spec/entaxis-ui-layout/placement.spec:92` | `layout::eui_frame` |
| `eui_clip_problems` | `0-spec/entaxis-ui-layout/placement.spec:106` | `layout::eui_clip_problems` |
| `eui_reject_layout` | `0-spec/entaxis-ui-layout/placement.spec:131` | `layout::eui_reject_layout` |
| `eui_place_layout` | `0-spec/entaxis-ui-layout/placement.spec:141` | `layout::eui_place_layout` |
| `eui_layout` | `0-spec/entaxis-ui-layout/placement.spec:185` | `layout::eui_layout` |
| `eui_snap` | `0-spec/entaxis-ui-layout/placement.spec:218` | `layout::eui_snap` |

### entaxis-ui-placement (11)

| 0.6.x function | 0.6.x source | Rust function |
|---|---|---|
| `eui_units` | `0-spec/entaxis-ui-placement.spec:37` | `placement::eui_units` |
| `eui_axis_request` | `0-spec/entaxis-ui-placement.spec:43` | `placement::eui_axis_request` |
| `eui_known_style` | `0-spec/entaxis-ui-placement.spec:56` | `placement::eui_known_style` |
| `eui_to_child` | `0-spec/entaxis-ui-placement.spec:87` | `placement::eui_to_child` |
| `eui_choose_layout` | `0-spec/entaxis-ui-placement.spec:104` | `placement::eui_choose_layout` |
| `eui_group_extent` | `0-spec/entaxis-ui-placement.spec:117` | `placement::eui_group_extent` |
| `eui_to_box` | `0-spec/entaxis-ui-placement.spec:122` | `placement::eui_to_box` |
| `eui_bad_group` | `0-spec/entaxis-ui-placement.spec:143` | `placement::eui_bad_group` |
| `eui_place_measured` | `0-spec/entaxis-ui-placement.spec:157` | `placement::eui_place_measured` |
| `eui_place_chosen` | `0-spec/entaxis-ui-placement.spec:188` | `placement::eui_place_chosen` |
| `eui_place_group` | `0-spec/entaxis-ui-placement.spec:230` | `placement::eui_place_group` |

### entaxis-ui-fitting (9 and the system `Fit`)

| 0.6.x function | 0.6.x source | Rust function |
|---|---|---|
| `eui_fit_grid` | `0-spec/entaxis-ui-fitting.spec:35` | `fitting::eui_fit_grid` |
| `eui_fit_width` | `0-spec/entaxis-ui-fitting.spec:47` | `fitting::eui_fit_width` |
| `eui_fit_rows` | `0-spec/entaxis-ui-fitting.spec:58` | `fitting::eui_fit_rows` |
| `eui_fit_point` | `0-spec/entaxis-ui-fitting.spec:65` | `fitting::eui_fit_point` |
| `eui_fit_start` | `0-spec/entaxis-ui-fitting.spec:82` | `fitting::eui_fit_start` |
| `eui_fit_trial` | `0-spec/entaxis-ui-fitting.spec:88` | `fitting::eui_fit_trial` |
| `eui_fit_winner` | `0-spec/entaxis-ui-fitting.spec:97` | `fitting::eui_fit_winner` |
| `eui_fit_step` | `0-spec/entaxis-ui-fitting.spec:103` | `fitting::eui_fit_step` |
| `eui_fit_climb` | `0-spec/entaxis-ui-fitting.spec:111` | `fitting::eui_fit_climb` |
| system `Fit`: `params` | `0-spec/entaxis-ui-fitting.spec:136` | `fitting::FitParams`, `fitting::fit_params` |
| `Fit`: `let cfg` | `0-spec/entaxis-ui-fitting.spec:148` | `fitting::fit_cfg` |
| `Fit`: `let point`, measures `rows`, `min_width`, `feasible` | `0-spec/entaxis-ui-fitting.spec:149` | `fitting::fit_measures` |
| `Fit`: operation `search` (the CLI's `hill-climb`) | `0-spec/entaxis-ui-fitting.spec:157` | `fitting::fit_search` |
| `Fit`: objective `compact` (the CLI's `optimize`) | `0-spec/entaxis-ui-fitting.spec:215` | `fitting::fit_compact` |

The page vocabulary fitting reads comes from `entaxis-ui`:

| 0.6.x function | 0.6.x source | Rust function |
|---|---|---|
| `frame` | `0-spec/entaxis-ui/page.spec:48` | `page::frame` |
| `page_frame` | `0-spec/entaxis-ui/page.spec:53` | `page::page_frame` |
| `valid_layout` | `0-spec/entaxis-ui/page.spec:58` | `page::valid_layout` |

### entaxis-ui-graph (7 and the system `GraphSearch`)

| 0.6.x function | 0.6.x source | Rust function |
|---|---|---|
| `graph_limits` | `0-spec/entaxis-ui-graph.spec:88` | `graph::graph_limits` |
| `graph_grid` | `0-spec/entaxis-ui-graph.spec:126` | `graph::graph_grid` |
| `graph_clearance` | `0-spec/entaxis-ui-graph.spec:153` | `graph::graph_clearance` |
| `graph_fit` | `0-spec/entaxis-ui-graph.spec:172` | `graph::graph_fit` |
| `graph_center` | `0-spec/entaxis-ui-graph.spec:200` | `graph::graph_center` |
| `graph_arrow` | `0-spec/entaxis-ui-graph.spec:209` | `graph::graph_arrow` |
| `graph_rank` | `0-spec/entaxis-ui-graph.spec:234` | `graph::graph_rank` |
| system `GraphSearch`: `params` | `0-spec/entaxis-ui-graph.spec:246` | `graph::GraphParams`, `graph::graph_search_params` |
| `GraphSearch`: `let request` (state `offer`) | `0-spec/entaxis-ui-graph.spec:262` | `graph::graph_search_request` |
| `GraphSearch`: the five invariants | `0-spec/entaxis-ui-graph.spec:275` | `graph::graph_search_invariants` |
| `GraphSearch`: measures `room`, `clearance`, `pitch`, `rank`, `selected`, `feasible` | `0-spec/entaxis-ui-graph.spec:284` | `graph::graph_search_measures` |
| `GraphSearch`: objective `readable` | `0-spec/entaxis-ui-graph.spec:427` | `graph::graph_search_readable` |

The operation `resize` sets the state `offer`; the functions above take it
as an argument.

### Beyond 0.6.x: the diagram of a state machine (6)

The module `diagram` has no 0.6.x original. 0.6.x `entaxis-ui-graph` leaves
cell assignments to the application and has no arc for a self-loop and no
place for an edge's label ("Loops, routing around intervening nodes and
separation of parallel edges require another routing policy",
records/graph-layout.md). A machine diagram needs both, and layout is this
library's (org decision adr-0040), so they are here (entaxis-ui
records/console-design.md D122), with the routing of an arc around the
circles between its ends (D127).

| Function | Rust function | What it adds |
|---|---|---|
| the arc of a self-loop | `diagram::graph_loop` | a quadratic curve above the node's circle, `LOOP` (20) units high, ending at `graph_arrow`'s end gap; marker 5, stroke 2.2 |
| the arc of a later self-loop of a node with several | `diagram::graph_loop_nested` | loop k (from 1) leaves the circle along (-(3 + k), -4) and ends at the end gap along (3 + k, -4), each normalised, so a node's loops nest with their ends apart, its middle the given rise above the circle (entaxis-ui records/console-design.md D169) |
| the place of an edge's label | `diagram::graph_label_at`, `graph_label` | the centre of the label box, `GAP` (4) units and half the arrowhead beside a point of the arc on the side it bends to (opposite for the opposite edge), or above a loop; `graph_label` at the arc's middle |
| an arc around the circles it passes | `diagram::graph_clear_arc` | `graph_arrow`'s arc between two nodes, bent further when it crosses the circle of a node between its ends: on the side it bends to, or below a node with a self-loop, until it keeps the radius and `GAP` past each such circle; its ends, marker and stroke stay `graph_arrow`'s |
| the place of a label beside a given arc | `diagram::graph_label_on` | `graph_label_at`'s place beside the arc it is given, such as `graph_clear_arc`'s |
| the positions of a diagram | `diagram::graph_place` | the nodes row by row in at most `COLUMNS` (4) columns, each row in the direction opposite to the one before, so a chain of states stays a chain of neighbours; `graph_fit` at the offered width, or at the full frame's width when none is offered (a static page); the pitch widened for the widest edge label and the rows for a loop and the tallest labels; every centre and arc, an arc between two nodes `graph_clear_arc`'s; every label clear of the node boxes, the arrowheads and the labels before it (below); the bounds of everything drawn |

Labels keep clear (entaxis-ui records/console-design.md D124). `graph_place`
reserves the box of every node (the square around its circle) and of every
arrowhead (a triangle `marker` strokes long and as wide at the arc's end,
along the arc's direction there); each label, in the links' order, then takes
the first of seven places along its arc (at 1/2, 3/8, 5/8, 1/4, 3/4, 1/8 and
7/8 of it) whose box overlaps none of those and no label placed before it.
When a label finds none, the grid's pitch and row distance (those it has more
than one of) grow by `STEP` (8) and every label is placed again, at most
`ROUNDS` (32) times; then the positions name the link in `unplaced` and hold
no layout (`label-limit`), as an unsupported fit holds none. A label box is
what the caller measured: a writer at build time estimates it, a runtime
measures it.

Self-loops keep clear (entaxis-ui records/console-design.md D169). A node's
one loop is `graph_loop`'s, its label above its top. A node's several loops
nest: the first `graph_loop`'s, each later one `graph_loop_nested`'s, its
middle above the one before by `GAP` and half the heights of the two labels,
`NEST` (12) at least; each of their labels has one place, right of all the
node's loops, its circle and their arrowheads by `GAP`, level with the
middle of its loop. No label, of an edge or a loop, takes a place whose box,
grown by half the stroke, meets the curve of a loop; the grid widens as
above while one finds none, and the row distance holds the tallest loops
with their labels.

Its records are `GraphLink`, `GraphPlaceRequest`, `GraphPlacedNode`,
`GraphPlacedEdge`, `GraphBounds`, `GraphPositions` and
`CheckedGraphPositions`. `graph_place` and everything it reaches are pure,
and its request and answer are plain records, lists, Ints, Numbers, texts
and Booleans, so a writer serialises the answer as it is and cir's wasm
writer can export it to a browser.

### Unknown results and errors

The functions below give null (unknown) or an error for some inputs; their
Rust results carry that. An `Opt` record can be unknown, a `Checked` record
holds an error in `error` (empty otherwise) and, where it can also be unknown,
`present`.

| Rust function | Result | Unknown when | Error |
|---|---|---|---|
| `layout::eui_variant` | `OptChoice` | valid variants, none matching (a negative viewport offer) | |
| `layout::eui_reserve`, `eui_intrinsic` | `OptNum` | a Fixed or Fraction request without its value | |
| `layout::eui_redistribute` | `CheckedShares` | | widths and demands of different counts (P-L3) |
| `layout::eui_linear`, `eui_shared`, `eui_axis` | `OptAxis` | a reservation is unknown | |
| `layout::eui_frame` | `CheckedFrame` | | a child index beyond an axis list (P-L3) |
| `layout::eui_clip_problems` | `CheckedFindings` | | frames and children of different counts, or a `z` naming no child (P-L3) |
| `layout::eui_place_layout` | `CheckedResult` | the block axis is unknown and no measurement is missing | axis lists and children of different counts (P-L3) |
| `layout::eui_snap` | `CheckedFrame` | | scale 0: `eui_snap(): division by zero` |
| `placement::eui_choose_layout` | `OptChoice` | `eui_variant` is unknown | |
| `placement::eui_place_measured` | `CheckedResult` | an absent request makes the Hug test unknown, and no validation finding decides | absent measurements where the test reads them: `eui_place_measured(): let.missing: len() of null` |
| `placement::eui_place_group` | `OptPlaced` | the choice is unknown | |
| `fitting::eui_fit_width` | `CheckedInt` | no variant admits the width | a variant without tracks: `eui_fit_width(): division by zero`; Int overflow (P-L2) |
| `fitting::eui_fit_rows` | `CheckedInt` | | zero columns and a group: `eui_fit_rows(): division by zero`; Int overflow |
| `fitting::eui_fit_point`, `eui_fit_start`, `eui_fit_trial` | `CheckedFitPoint` | | Int overflow |
| `fitting::eui_fit_step` | `CheckedListOfFitPoint` | an empty trace | Int overflow |
| `fitting::eui_fit_climb`, `fit_search` | `CheckedFitReport` | | Int overflow |
| `fitting::fit_measures` | `CheckedFitMeasures` | | Int overflow |
| `fitting::fit_compact` | `CheckedFitOptimum` | | Int overflow in a candidate's run |
| `page::valid_layout` | `CheckedBool` | | Int overflow |
| `graph::graph_limits` | `CheckedGraphLimits` | | Int overflow |
| `graph::graph_grid` | `CheckedGraphLayout` | | Int overflow |
| `graph::graph_clearance`, `graph_rank` | `CheckedInt` | | Int overflow |
| `graph::graph_fit` | `CheckedGraphFit` | | Int overflow |
| `graph::graph_center` | `CheckedGraphPoint` | a cell outside the axes (absent) | Int overflow |
| `graph::graph_arrow` | `CheckedGraphArrow` | an endpoint outside the axes, or a self-loop (absent) | Int overflow |
| `graph::graph_search_invariants` | `CheckedBool` | | Int overflow |
| `graph::graph_search_measures` | `CheckedGraphMeasures` | | Int overflow |
| `graph::graph_search_readable` | `CheckedGraphOptimum` | | Int overflow in a run |
| `diagram::graph_loop` | `CheckedGraphArrow` | a cell outside the axes (absent) | Int overflow |
| `diagram::graph_label_at`, `graph_label` | `CheckedGraphPoint` | a cell outside the axes (absent) | Int overflow |
| `diagram::graph_place` | `CheckedGraphPositions` | | a link that names no node, a label box that is no box (P-L3); Int overflow |
| `num::sqrt` | `CheckedNum` | | a negative number: `sqrt(): argument must not be negative` |

`eui_layout`, `eui_linear` and `eui_place_chosen` call these with inputs they
build or have validated, so their results stay as in 0.6.x; each checks that
and would panic otherwise. Validated layouts never reach a P-L3 error.

### The searches

`fit_compact` and `graph_search_readable` run the objective's grid as
`optimize` does: every combination of the `vary` ranges, the first key
changing slowest (42 and 348 candidates). A candidate is feasible when its run
breaks no invariant and meets `subject_to`. The best is the feasible candidate
of least (`minimize`) or greatest (`maximize`) value; a tie keeps the earlier
candidate in grid order, as `optimize` sorts its rows stably. Each result holds
the candidate count, the feasible count, the best (absent when none is
feasible) and every candidate in grid order with its value and measures.

### Built-ins and helpers

| 0.6.x | Rust |
|---|---|
| `min`, `max`, `abs`, `floor`, `ceil`, `round`, `sqrt`, `sum` of numbers | `num::min`, `num::max`, `num::abs`, `num::floor`, `num::ceil`, `num::round`, `num::sqrt`, `num::sum` |
| `min`, `max` of ints | `i64::min`, `i64::max` |
| `lower`, `trim`, `parse_number` | `text::lower`, `text::trim`, `text::parse_number` (a `ParsedNumber`: absent, an Int kept exactly in `int_value`, or a binary64 number) |
| `default(x, d)` | `opt::default_num`, `opt::default_str`, `opt::default_bool`, `opt::default_num_map`, `layout::default_measurements` |
| `m[k]`, `has(m, k)` | `opt::lookup_num`, `opt::lookup_str` |
| `contains`, `len(set(xs)) == len(xs)` of texts | `opt::contains_text`, `opt::distinct_texts` |
| `box[axis]` | `layout::layout_extent` |
| a finding literal without deficit | `layout::plain_finding` |

## Records

| 0.6.x record | 0.6.x source | Rust record |
|---|---|---|
| `Size` | `0-spec/entaxis-ui-layout.spec:5` | `layout::Size` |
| `Variant` | `0-spec/entaxis-ui-layout.spec:13` | `layout::Variant` |
| `Choice` | `0-spec/entaxis-ui-layout.spec:21` | `layout::Choice` |
| `Measurement` | `0-spec/entaxis-ui-layout.spec:27` | `layout::Measurement` |
| `Child` | `0-spec/entaxis-ui-layout.spec:33` | `layout::Child` |
| `Layout` | `0-spec/entaxis-ui-layout.spec:45` | `layout::Layout` |
| `Frame` | `0-spec/entaxis-ui-layout.spec:62` | `layout::Frame` |
| `Finding` | `0-spec/entaxis-ui-layout.spec:72` | `layout::Finding` |
| `Result` | `0-spec/entaxis-ui-layout.spec:84` | `layout::Result` |
| `Demand` | `0-spec/entaxis-ui-layout/allocation.spec:4` | `layout::Demand` |
| `Shares` | `0-spec/entaxis-ui-layout/allocation.spec:11` | `layout::Shares` |
| `Axis` | `0-spec/entaxis-ui-layout/allocation.spec:17` | `layout::Axis` |
| `Responsive` | `0-spec/entaxis-ui-placement.spec:6` | `placement::Responsive` |
| `Preferred` | `0-spec/entaxis-ui-placement.spec:12` | `placement::Preferred` |
| `Placement` | `0-spec/entaxis-ui-placement.spec:20` | `placement::Placement` |
| `Placed` | `0-spec/entaxis-ui-placement.spec:30` | `placement::Placed` |
| `entaxis-ui-engine::UiInstance` | `0-spec/entaxis-ui-engine/projection.spec:31` | `engine::UiInstance` |
| `entaxis-ui-engine::UiTree` | `0-spec/entaxis-ui-engine/projection.spec:50` | `engine::UiTree` |
| `FitInput` | `0-spec/entaxis-ui-fitting.spec:9` | `fitting::FitInput` |
| `FitPoint` | `0-spec/entaxis-ui-fitting.spec:16` | `fitting::FitPoint` |
| `FitReport` | `0-spec/entaxis-ui-fitting.spec:25` | `fitting::FitReport` |
| `entaxis-ui::PageVariant` | `0-spec/entaxis-ui/page.spec:25` | `page::PageVariant` |
| `entaxis-ui::PageLayout` | `0-spec/entaxis-ui/page.spec:35` | `page::PageLayout` |
| `GraphLabel` | `0-spec/entaxis-ui-graph.spec:8` | `graph::GraphLabel` |
| `GraphRequest` | `0-spec/entaxis-ui-graph.spec:14` | `graph::GraphRequest` |
| `GraphLimits` | `0-spec/entaxis-ui-graph.spec:24` | `graph::GraphLimits` |
| `GraphLayout` | `0-spec/entaxis-ui-graph.spec:38` | `graph::GraphLayout` |
| `GraphFit` | `0-spec/entaxis-ui-graph.spec:56` | `graph::GraphFit` |
| `GraphCell` | `0-spec/entaxis-ui-graph.spec:65` | `graph::GraphCell` |
| `GraphPoint` | `0-spec/entaxis-ui-graph.spec:71` | `graph::GraphPoint` |
| `GraphArrow` | `0-spec/entaxis-ui-graph.spec:77` | `graph::GraphArrow` |

The systems' params, measures and search results are records of their own:
`FitParams`, `FitMeasures`, `FitCandidate`, `FitOptimum`, `GraphParams`,
`GraphMeasures`, `GraphCandidate`, `GraphOptimum`. The unknown and failed
results are the `Opt` and `Checked` records of the table above.

## Tests

`tests/` holds every case of the fixtures and examples, under the name of the
0.6.x function and the case's number in source order:

| Tests | 0.6.x source |
|---|---|
| `layout_cases.rs` | `fixtures/layout/entaxis-layout-cases.spec`: `eui_layout_evidence` 1, `eui_sizes` 6, `eui_layout_codes` 14 |
| `layout_edges.rs` | `fixtures/layout/entaxis-layout-edges.spec`: `layout_edges_at_scale` 3, `layout_repeated_caps` 3, `layout_single_offset` 4 |
| `placement_cases.rs` | `fixtures/layout/entaxis-placement-cases.spec`: `placement_chapter_case` 3, `placement_list_case` 2, `placement_bad_case` 5 |
| `layout_examples.rs` | `examples eui_variant` of `0-spec/entaxis-ui-layout.spec`: 9 |
| `fitting.rs` | the 6 scenarios of `Fit`; the objective `compact` at `min_card` 320, 360 and 385 as `ui-results.spec` (scenario `layouts`) checks the CLI's `optimize` and `hill-climb`; `examples valid_layout` of `0-spec/entaxis-ui/page.spec`: 3 |
| `graph.rs` | the 7 scenarios of `GraphSearch`; the property `safe` over the 7 states `explore` reaches; the objective `readable` at widths 278, 333, 348, 428 and 496 as the portable check queries it (348 candidates, a feasible best, its value the selected rank) |
| `diagram.rs` | no 0.6.x source: the loop's arc, the labels of opposite edges and of loops, the fixture machine of entaxis-ui (five states, a self-loop, two parallel edges) placed row by row, the second row backwards, in its full frame with its bounds, its cells across a resize, `graph_fit`'s choice against the objective `readable` over its grid at widths 278, 333, 348, 428 and 496, one and seventeen nodes, measured labels, and unsupported input refused by name |
| `labels.rs` | no 0.6.x source: no label overlaps another label, a node box or an arrowhead where diagonals cross, for three parallel edges with labels (the pitch widened) and in a dense machine of nine states with loops, a long diagonal and an edge over two rows; a label without a place refused by its link |
| `builtins.rs` | the built-ins above, against the answers of the pinned Entaxis release; `parse_number` also against the IEEE nearest number on 20000 random decimals; `lower` on 400 random texts the release lowered (`data/lower_random.txt`) |
| `direct_calls.rs` | inputs outside the fixtures, each as the pinned release answers it: unknown results, errors and their messages, absent optional fields; and the deliberate differences: an overflowing input for every Int function (P-L2) and every function of parallel lists (P-L3) |

The searches' feasible counts and best candidates are also compared with the
output of `optimize` from the pinned release.

The placement fixture projects its trees with `entaxis-ui` and
`entaxis-ui-engine`, which stay outside this library; its tests hold those
projections as the pinned release evaluates them.

A test whose f64 result differs from the 0.6.x expectation keeps the
expectation and is ignored with the reason `f64 differs from 0.6.x`; none is.

## Differences from 0.6.x

Closed, each tested against the pinned release's answer for the same input:

- `parse_number`: digits alone give an Int kept exactly within 64 bits, and
  a `0x` or `0b` literal beyond 2^63 - 1 is no number; any other decimal is
  the nearest binary64 number, ties to even, absent beyond the binary64 range.
- `eui_variant` with valid variants of which none matches is unknown, and so
  are `eui_choose_layout` and `eui_place_group` then.
- Errors: a division by zero (`eui_snap`, `eui_fit_width`, `eui_fit_rows`)
  and `sqrt` of a negative number return 0.6.x's message.
- Unvalidated inputs: a Fixed or Fraction request without its value makes
  `eui_reserve`, `eui_intrinsic`, `eui_linear`, `eui_shared`, `eui_axis` and
  `eui_place_layout` unknown; `eui_place_measured` is unknown or stops with
  0.6.x's error exactly where 0.6.x is or does; `eui_fit_width` without a
  variant for the width and `eui_fit_step` of an empty trace are unknown.
  Absent optional fields read as null in comparisons, as in 0.6.x.
- `lower`: the full Unicode mapping 0.6.x applies (Unicode 17 data, `İ` to
  `i̇`) and its Final_Sigma context. All 134076 characters of planes 0, 1 and
  14 (and samples of 2, 3, 15 and 16) were compared once, alone and in both
  sigma contexts; `data/lower_random.txt` stays as a test.

Remaining, decided by org as P-L1: Number is binary64 (cir/1 §0). 0.6.x
keeps an integer-valued Number exact up to 64 bits and makes a float that
overflows null; binary64 rounds an integer beyond 2^53 and overflows to
infinity. So a length, a token value stored in a `Size`, or a `GraphPoint`
coordinate beyond 2^53 in magnitude, and a Number beyond the binary64 range,
differ. It goes to the numbers design of spec (an exact 64-bit Integer, a
Number overflow as a named refusal) and to cir C-1. No test differs because
of it; one that did would keep the 0.6.x expectation and be ignored naming
P-L1.

Deliberate differences, decided by org:

- P-L2, Int beyond 64 bits. An Int input or step whose result would leave
  `i64` is refused with an error naming the function, the operation and its
  operands. 0.6.x instead continues in the unsigned range up to 2^64 - 1 and
  then in floats (`3037000500 * 3037000500` is 9223372037000250000 there;
  here `graph_limits` refuses it). Within 2^30 in magnitude for every Int
  input (and a fit's groups in total) nothing is refused except the square
  of an arrow's span beyond 3037000499 units (`int_within_2_30`).
- P-L3, parallel lists of different lengths in a direct call
  (`eui_redistribute`, `eui_frame`, `eui_clip_problems`,
  `eui_place_layout`). They are refused with an error naming the function
  and the two lengths. 0.6.x reads a missing entry as null, which leaves a
  record field null, has no effect, or stops with its own error
  (`eui_frame(): cannot subtract 12.5 and null`). Validated layouts never
  reach it.
