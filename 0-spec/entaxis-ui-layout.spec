systems 2

/// Portable horizontal layout. All lengths are logical units, all dimensions include padding.
package entaxis-ui-layout;

/// Request on one axis. Missing requests use Hug. Fill defaults to weight one.
struct Size {
    kind: String,
    value: Number?,
    min: Number?,
    max: Number?,
}

/// Named ancestor or viewport offers made before measuring a branch.
struct Variant {
    name: String,
    ancestor: String?,
    min_width: Number?,
    max_width: Number?,
}

/// Selected branch or the rejection code.
struct Choice {
    selected: String,
    code: String,
}

/// A browser or native text measurement at the allocated width.
struct Measurement {
    width: Number,
    height: Number,
}

/// Entries arrive in reading order. An absent branch contributes no entry.
struct Child {
    id: String,
    width: Size?,
    height: Size?,
    preferred_width: Number?,
    preferred_height: Number?,
    measurements: List<Measurement>?,
    required: Bool?,
}

/// A missing extent is content-sized. Scroll uses an unbounded content axis inside a bounded
/// viewport.
struct Layout {
    id: String,
    kind: String,
    width: Number?,
    height: Number?,
    padding: Number?,
    border: Number?,
    gap: Number?,
    direction: String?,
    writing: String?,
    align: String?,
    distribution: String?,
    overflow: String?,
    scroll_axis: String?,
}

/// Visual rectangle with physical coordinates and source-order paint index.
struct Frame {
    id: String,
    x: Number,
    y: Number,
    width: Number,
    height: Number,
    z: Int,
}

/// A local layout diagnosis, joined to source locations by the adapter.
struct Finding {
    code: String,
    parent: String,
    axis: String,
    path: List<String>,
    correction: String,
    deficit: Number?,
    reservations: List<Number>?,
    gap_space: Number?,
}

/// The measured box, placed children and all observations.
struct Result {
    width: Number,
    height: Number,
    frames: List<Frame>,
    findings: List<Finding>,
}

/// Choose only from complete ordered predicates. The caller supplies ancestor bounds only.
fn eui_variant(offers: Map<String, Number>, variants: List<Variant>) -> Choice {
    let n = len(variants);
    let valid = n > 0 && len(set(pluck(variants, "name"))) == n
        && all(range(n), |i| eui_variant_valid(offers, variants[i], i == n - 1));
    if valid {
        let v = find(variants, |x| eui_matches_offer(offers, x));
        {selected: v.name, code: ""}
    } else {
        {selected: "", code: "UI103"}
    }
}

examples eui_variant {
    case(
        {viewport: 319},
        [{name: "wide", min_width: 320}, {name: "base"}],
    ) => {selected: "base", code: ""};
    case(
        {viewport: 320},
        [{name: "wide", min_width: 320}, {name: "base"}],
    ) => {selected: "wide", code: ""};
    case(
        {viewport: 321},
        [{name: "wide", min_width: 320}, {name: "base"}],
    ) => {selected: "wide", code: ""};
    case(
        {viewport: 800, pane: 300},
        [
            {name: "rail", ancestor: "pane", max_width: 360},
            {name: "body", min_width: 400},
            {name: "base"},
        ],
    ) => {selected: "rail", code: ""};
    case(
        {viewport: 300},
        [{name: "invalid", ancestor: "self", min_width: 300}, {name: "base"}],
    ) => {selected: "", code: "UI103"};
    case(
        {viewport: 300, self: 300},
        [{name: "invalid", ancestor: "self", min_width: 300}, {name: "base"}],
    ) => {selected: "", code: "UI103"};
    case(
        {viewport: 500},
        [{name: "narrow", max_width: 700}, {name: "wide", min_width: 450}, {name: "base"}],
    ) => {selected: "narrow", code: ""};
    case(
        {pane: 380},
        [{name: "compact", max_width: 379, ancestor: "pane"}, {name: "base"}],
    ) => {selected: "base", code: ""};
    case({viewport: 800}, [{name: "missing", min_width: 300}]) => {selected: "", code: "UI103"};
}

/// A final unconditional fallback is mandatory and precedents need definite offers.
fn eui_variant_valid(offers: Map<String, Number>, v: Variant, fallback: Bool) -> Bool {
    let name = default(v.ancestor, "viewport");
    let low = default(v.min_width, 0);
    v.name != ""
        && (if fallback {
            v.ancestor == null && v.min_width == null && v.max_width == null
        } else {
            name != "" && name != "self" && has(offers, name) && offers[name] >= 0
                && (v.min_width != null || v.max_width != null)
                && low >= 0
                && low <= default(v.max_width, low)
        })
}

/// Inclusive endpoints, first match in source order.
fn eui_matches_offer(offers: Map<String, Number>, v: Variant) -> Bool {
    let offered = default(offers[default(v.ancestor, "viewport")], 0);
    offered >= default(v.min_width, 0) && offered <= default(v.max_width, offered)
}
