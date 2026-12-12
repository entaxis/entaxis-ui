/// Independent input and geometry contracts from Entaxis UI sections 6 and 11.
package entaxis-layout-cases;
use entaxis-ui-layout;

/// Four edges relative to the parent, in CSS pixels.
struct ExpectedBox {
    id: String,
    edges: List<Number>,
}

/// A named case couples authored requests with hand-specified geometry.
struct LayoutCase {
    box: entaxis-ui-layout::Layout,
    children: List<entaxis-ui-layout::Child>,
    expected: List<ExpectedBox>,
    title: String,
}

/// Each layout function accepts arbitrary sibling counts. This fixture has two Fill children.
fn eui_weighted(id: String, width: Number?, cap: Number?) -> LayoutCase {
    {
        title: if cap != null {
            "Capped allocation"
        } else if width == 220 {
            "Retained reservations"
        } else {
            "Weighted allocation"
        },
        box: {id: id, kind: "row", width: width, height: 56, gap: 20},
        children: [
            {id: "fixed", width: {kind: "fixed", value: 200}, height: {kind: "fill"}},
            {id: "first", width: {kind: "fill", max: cap}, height: {kind: "fill"}},
            {id: "second", width: {kind: "fill", value: 2}, height: {kind: "fill"}},
        ],
        expected: if width == 1000 {
            [
                {id: "fixed", edges: [0, 0, 200, 56]},
                {id: "first", edges: [220, 0, if cap == null { 473.3333333333 } else { 420 }, 56]},
                {
                    id: "second",
                    edges: [if cap == null { 493.3333333333 } else { 440 }, 0, 1000, 56],
                },
            ]
        } else if width == 220 {
            [
                {id: "fixed", edges: [0, 0, 200, 56]},
                {id: "first", edges: [220, 0, 220, 56]},
                {id: "second", edges: [240, 0, 240, 56]},
            ]
        } else {
            []
        },
    }
}

/// A centered float above the substrate, then a constrained column and an RTL row.
fn eui_layout_cases() -> List<LayoutCase> {
    [
        eui_weighted("L01", 1000, null),
        eui_weighted("L02", 1000, 200),
        eui_weighted("L03", 220, null),
        {
            title: "Shared rectangle",
            box: {id: "stack", kind: "stack", width: 296, height: 88, padding: 8, align: "center"},
            children: [
                {id: "base", width: {kind: "fill"}, height: {kind: "fill"}},
                {
                    id: "above",
                    width: {kind: "fixed", value: 120},
                    height: {kind: "fixed", value: 40},
                },
            ],
            expected: [
                {id: "base", edges: [8, 8, 288, 80]},
                {id: "above", edges: [88, 24, 208, 64]},
            ],
        },
        {
            title: "Vertical distribution",
            box: {
                id: "column",
                kind: "column",
                width: 296,
                height: 112,
                border: 2,
                padding: 6,
                gap: 8,
                align: "end",
            },
            children: [
                {
                    id: "first",
                    width: {kind: "fraction", value: 0.5},
                    height: {kind: "fixed", value: 48},
                },
                {id: "second", width: {kind: "fill"}, height: {kind: "fill"}},
            ],
            expected: [
                {id: "first", edges: [148, 8, 288, 56]},
                {id: "second", edges: [8, 64, 288, 104]},
            ],
        },
        {
            title: "Right to left",
            box: {
                id: "rtl",
                kind: "row",
                width: 296,
                height: 56,
                direction: "rtl",
                gap: 8,
                distribution: "space-between",
            },
            children: [
                {id: "first", preferred_width: 96, preferred_height: 56},
                {id: "second", preferred_width: 120, preferred_height: 56},
            ],
            expected: [
                {id: "first", edges: [200, 0, 296, 56]},
                {id: "second", edges: [0, 0, 120, 56]},
            ],
        },
    ]
}

/// Compare numeric edges in logical units, or in physical pixels at a declared scale.
fn eui_edges_match(actual: List<Number>, expected: List<Number>, tolerance: Number) -> Bool {
    len(actual) == 4 && len(expected) == 4 && all(
        range(4),
        |i| abs(actual[i] - expected[i]) <= tolerance,
    )
}

/// Compare logical edges without depending on the target's pixel rounding.
fn eui_geometry_matches(sample: LayoutCase) -> Bool {
    let r = eui_layout(sample.box, sample.children);
    let fs = r.frames;
    len(fs) == len(sample.expected) && all(
        range(len(fs)),
        |i| {
            let f = fs[i];
            let e = sample.expected[i];
            f.id == e.id && f.z == i && eui_edges_match(
                [f.x, f.y, f.x + f.width, f.y + f.height],
                e.edges,
                0.000001,
            )
        },
    )
        && (if sample.box.id == "L03" {
            len(r.findings) == 1 && r.findings[0].code == "UI102" && r.findings[0].parent == "L03"
                && r.findings[0].deficit == 20
                && r.findings[0].reservations == [200, 0, 0]
                && r.findings[0].gap_space == 40
        } else {
            r.findings == []
        })
}

/// Cases with independent geometry checks, plus an unbounded allocation refusal.
fn eui_layout_evidence() -> List<String> {
    let hug = eui_weighted("L04", null, null);
    let rejection = eui_layout(hug.box, hug.children);
    pluck(pluck(filter(eui_layout_cases(), |s| eui_geometry_matches(s)), "box"), "id")
        + (if rejection.frames == [] && pluck(rejection.findings, "code") == ["UI101", "UI101"]
            && rejection.findings[0].path == ["L04.width", "first.fill", "L04.width"] {
            ["L04"]
        } else {
            []
        })
}

examples eui_layout_evidence {
    case() => ["L01", "L02", "L03", "stack", "column", "rtl", "L04"];
}

/// Verify additional constraint families independently of paint.
fn eui_sizes(b: entaxis-ui-layout::Layout, cs: List<entaxis-ui-layout::Child>) -> List<Number> {
    let r = eui_layout(b, cs);
    [r.width, r.height] + pluck(r.frames, "width") + pluck(r.frames, "height")
}

examples eui_sizes {
    case(
        {id: "row", kind: "row", width: 100},
        [
            {id: "a", width: {kind: "fill", min: 10, max: 20}},
            {id: "b", width: {kind: "fill", value: 2, min: 10, max: 40}},
            {id: "c", width: {kind: "fill"}},
        ],
    ) => [100, 0, 20, 40, 40, 0, 0, 0];
    case(
        {id: "line", kind: "row", width: 100, gap: 10},
        [{id: "a", width: {kind: "fraction", value: 0.25}}, {id: "b", width: {kind: "fill"}}],
    ) => [100, 0, 25, 65, 0, 0];
    case(
        {id: "hug", kind: "column", gap: 5},
        [
            {id: "a", preferred_width: 70, preferred_height: 40},
            {id: "b", width: {kind: "fill"}, preferred_height: 10},
        ],
    ) => [70, 55, 70, 70, 40, 10];
    case(
        {id: "wrap", kind: "row", width: 60},
        [
            {
                id: "text",
                width: {kind: "fill"},
                preferred_height: 12,
                measurements: [{width: 60, height: 24}, {width: 120, height: 12}],
            },
        ],
    ) => [60, 24, 60, 24];
    case(
        {id: "scroller", kind: "scroll", height: 40, width: 100, scroll_axis: "height"},
        [
            {id: "a", preferred_width: 40, preferred_height: 50},
            {id: "b", preferred_width: 40, preferred_height: 50},
        ],
    ) => [100, 40, 40, 40, 50, 50];
    case({id: "empty", kind: "row", gap: 4, padding: 5}, []) => [10, 10];
}

/// The codes are stable even if the suggested correction changes.
fn eui_layout_codes(b: entaxis-ui-layout::Layout,
    cs: List<entaxis-ui-layout::Child>) -> List<String> {
    pluck(eui_layout(b, cs).findings, "code")
}

examples eui_layout_codes {
    case(
        {id: "viewport", kind: "scroll", height: 60, width: 50, scroll_axis: "height"},
        [{id: "submit", preferred_width: 100, preferred_height: 50, required: true}],
    ) => ["UI102", "UI104"];
    case(
        {id: "viewport", kind: "scroll", height: 60, width: 50, scroll_axis: "height"},
        [{id: "submit", preferred_width: 50, preferred_height: 100, required: true}],
    ) => [];
    case({id: "viewport", kind: "scroll", width: 50, scroll_axis: "height"}, []) => ["UI100"];
    case({id: "p", kind: "row", gap: -1}, []) => ["UI100"];
    case(
        {id: "p", kind: "row", width: 100},
        [{id: "a", width: {kind: "fixed", value: 10, max: 9}}],
    ) => ["UI100"];
    case({id: "p", kind: "row"}, [{id: "a", width: {kind: "fill", value: 0}}]) => ["UI100"];
    case({id: "p", kind: "row"}, [{id: "a", width: {kind: "fraction", value: 1.2}}]) => ["UI100"];
    case({id: "p", kind: "row"}, [{id: "a", width: {kind: "hug", min: 12, max: 6}}]) => ["UI100"];
    case(
        {id: "p", kind: "scroll", height: 100, scroll_axis: "height"},
        [{id: "a", height: {kind: "fraction", value: 0.5}}],
    ) => ["UI101"];
    case({id: "p", kind: "column"}, [{id: "a", width: {kind: "fill"}}]) => ["UI101"];
    case({id: "p", kind: "column", writing: "vertical-rl"}, []) => ["UI401"];
    case(
        {id: "p", kind: "row", width: 80, overflow: "clip"},
        [{id: "action", required: true, preferred_width: 100, preferred_height: 32}],
    ) => ["UI102", "UI104"];
    case(
        {id: "p", kind: "row", width: 80},
        [{id: "text", width: {kind: "fill"}, measurements: [{width: 100, height: 32}]}],
    ) => ["UI105"];
    case({id: "p", kind: "row"}, [{id: "a"}, {id: "a"}]) => ["UI012"];
}
