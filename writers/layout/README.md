# ui-layout

Layout, placement, fitting and graph layout of entaxis-ui as a Rust library
that cir-read-rust reads into cir/1 (org decision adr-0040). It ports the 0.6.x
Entaxis packages one to one: every function and record keeps its 0.6.x name.
The crate has no dependencies.

## Reading rules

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
  `parse_number` from slices at character boundaries and comparisons.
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

### Built-ins and helpers

| 0.6.x | Rust |
|---|---|
| `min`, `max`, `abs`, `floor`, `ceil`, `round`, `sqrt`, `sum` of numbers | `num::min`, `num::max`, `num::abs`, `num::floor`, `num::ceil`, `num::round`, `num::sqrt`, `num::sum` |
| `min`, `max` of ints | `i64::min`, `i64::max` |
| `lower`, `trim`, `parse_number` | `text::lower`, `text::trim`, `text::parse_number` |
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

## Tests

`tests/` holds every case of the fixtures and examples, under the name of the
0.6.x function and the case's number in source order:

| Tests | 0.6.x source |
|---|---|
| `layout_cases.rs` | `fixtures/layout/entaxis-layout-cases.spec`: `eui_layout_evidence` 1, `eui_sizes` 6, `eui_layout_codes` 14 |
| `layout_edges.rs` | `fixtures/layout/entaxis-layout-edges.spec`: `layout_edges_at_scale` 3, `layout_repeated_caps` 3, `layout_single_offset` 4 |
| `placement_cases.rs` | `fixtures/layout/entaxis-placement-cases.spec`: `placement_chapter_case` 3, `placement_list_case` 2, `placement_bad_case` 5 |
| `layout_examples.rs` | `examples eui_variant` of `0-spec/entaxis-ui-layout.spec`: 9 |
| `builtins.rs` | the built-ins above, against the answers of the pinned Entaxis release |

The placement fixture projects its trees with `entaxis-ui` and
`entaxis-ui-engine`, which stay outside this library; its tests hold those
projections as the pinned release evaluates them.

A test whose f64 result differs from the 0.6.x expectation keeps the
expectation and is ignored with the reason `f64 differs from 0.6.x`.

## Differences from 0.6.x

- `parse_number` of an integer beyond 2^53: 0.6.x keeps 64-bit integers
  exact, a binary64 number cannot (ignored test
  `parse_number_integer_beyond_2_53`). A decimal whose digits exceed 2^53 or
  whose exponent exceeds 22 in magnitude may differ in its last bits.
- Int arithmetic: 0.6.x continues in floats when a 64-bit integer overflows;
  `i64` wraps.
- `lower` lowers ASCII letters and the Kelvin sign, the one character outside
  ASCII whose lower case is ASCII. Other characters are kept. It lowers only
  layout kinds in `eui_to_box`, and a kind outside ASCII is refused (UI401)
  either way.
- `eui_variant` of valid variants that all fail to match (a negative viewport
  offer): 0.6.x selects null, the port selects `""`.
- Inputs outside a function's contract: `eui_reserve` of a Fixed or Fraction
  without a value computes with 0 where 0.6.x fails; `eui_place_measured`
  reads absent measurements as none. `eui_layout` validates sizes before
  either can happen.
