/// Boundary tests for rounding, capped allocation, validation and physical placement.
package entaxis-layout-edges;
use entaxis-ui-layout;

/// Shared edges remain coincident and the last edge never exceeds the rounded parent.
fn layout_edges_at_scale(width: Number, scale: Number) -> Bool {
    let box = {id: "columns", kind: "row", width: width};
    let children = map(range(7), |i| {id: str(i), width: {kind: "fill", value: i + 1}});
    let r = eui_layout(box, children);
    let fs = map(r.frames, |f| eui_snap(f, scale));
    r.findings == [] && fs[0].x == 0 && all(range(6), |i| fs[i].x + fs[i].width == fs[i + 1].x)
        && last(fs).x + last(fs).width == round(width * scale) / scale
}

examples layout_edges_at_scale {
    case(321, 1) => true;
    case(321.25, 2) => true;
    case(1000, 2) => true;
}

/// Three different caps freeze in successive rounds before assigning the remainder.
fn layout_repeated_caps(width: Number) -> List<Number> {
    let r = eui_layout(
        {id: "four", kind: "row", width: width},
        [
            {id: "one", width: {kind: "fill", max: 10}},
            {id: "two", width: {kind: "fill", max: 26}},
            {id: "three", width: {kind: "fill", max: 31}},
            {id: "four", width: {kind: "fill"}},
        ],
    );
    pluck(r.frames, "width")
}

examples layout_repeated_caps {
    case(100) => [10, 26, 31, 33];
    case(82) => [10, 24, 24, 24];
    case(40) => [10, 10, 10, 10];
}

/// A single item never divides spare width into gaps.
fn layout_single_offset(distribution: String) -> Number {
    let r = eui_layout(
        {id: "row", kind: "row", width: 200, distribution: distribution},
        [{id: "text", preferred_width: 20}],
    );
    r.frames[0].x
}

examples layout_single_offset {
    case("start") => 0;
    case("end") => 180;
    case("center") => 90;
    case("space-between") => 0;
}
