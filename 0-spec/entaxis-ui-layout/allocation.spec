systems 2

part entaxis-ui-layout;

/// One child projected to one axis.
struct Demand {
    id: String,
    size: Size,
    preferred: Number?,
}

/// Bookkeeping for redistributing spare space after freezing capped fills.
struct Shares {
    widths: List<Number>,
    remaining: Number,
}

/// Sizes and offsets are both in logical order. Mirroring and snapping happen later.
struct Axis {
    inner: Number,
    sizes: List<Number>,
    offsets: List<Number>,
    findings: List<Finding>,
}

/// A missing request is Hug. Preferred dimensions come from the target.
fn eui_demand(c: Child, axis: String, preferred: Number?) -> Demand {
    {id: c.id, size: default(c[axis], {kind: "hug"}), preferred: preferred}
}

/// Bound a request without rounding.
fn eui_clamp(v: Number, s: Size) -> Number {
    let n = max(v, default(s.min, 0));
    min(n, default(s.max, n))
}

/// Fraction always uses the inner extent before gaps. Fill starts at its minimum.
fn eui_reserve(d: Demand, inner: Number) -> Number {
    let s = d.size;
    eui_clamp(
        if s.kind == "fill" {
            0
        } else if s.kind == "fraction" {
            s.value * inner
        } else if s.kind == "fixed" {
            s.value
        } else {
            default(d.preferred, 0)
        },
        s,
    )
}

/// Only unsaturated Fill children share the remaining budget.
fn eui_weight(s: Size, n: Number) -> Number {
    if s.kind == "fill" && (s.max == null || n < s.max) { default(s.value, 1) } else { 0 }
}

/// One round issues all shares simultaneously. Each incomplete round caps at least one child.
fn eui_redistribute(demands: List<Demand>, a: Shares) -> Shares {
    let indices = range(len(demands));
    let weights = map(indices, |i| eui_weight(demands[i].size, a.widths[i]));
    let total = sum(weights);
    if total == 0 {
        a
    } else {
        let next = map(
            indices,
            |i| eui_clamp(a.widths[i] + a.remaining * (weights[i] / total), demands[i].size),
        );
        {widths: next, remaining: max(0, a.remaining - (sum(next) - sum(a.widths)))}
    }
}

/// A child's offset within its free space. Space-between is handled by the gap.
fn eui_offset(mode: String, spare: Number) -> Number {
    if mode == "end" { spare } else if mode == "center" { spare / 2 } else { 0 }
}

/// Place starts cumulatively in logical order.
fn eui_positions(sizes: List<Number>, gap: Number, distribution: String,
    spare: Number) -> List<Number> {
    let between = if distribution == "space-between" && len(sizes) > 1 {
        spare / (len(sizes) - 1)
    } else {
        0
    };
    let start = eui_offset(distribution, spare);
    let edges = fold(sizes, [start], |xs, size| append(xs, last(xs) + size + gap + between));
    slice(edges, 0, len(sizes))
}

/// Required space is reported per child. A sub-pixel floating point residue is harmless.
fn eui_deficit(box: Layout, axis: String, sizes: List<Number>, gaps: Number,
    delta: Number) -> List<Finding> {
    if delta <= 0.0000001 {
        []
    } else {
        [
            {
                code: "UI102",
                parent: box.id,
                axis: axis,
                path: [box.id, axis],
                correction: "Increase the offer or reduce the reservations.",
                deficit: delta,
                reservations: sizes,
                gap_space: gaps,
            },
        ]
    }
}

/// A flexible request without an independent basis cannot be measured.
fn eui_unresolved(box: Layout, axis: String, ds: List<Demand>, linear: Bool) -> List<Finding> {
    let basis = !linear && any(
        ds,
        |d| d.size.kind == "fixed" || d.preferred != null || default(d.size.min, 0) > 0,
    );
    map(
        filter(ds, |d| d.size.kind == "fraction" || d.size.kind == "fill" && !basis),
        |d| {
            code: "UI101",
            parent: box.id,
            axis: axis,
            path: [box.id + "." + axis, d.id + "." + d.size.kind, box.id + "." + axis],
            correction: "Bound the axis or choose Hug.",
        },
    )
}

/// Reserve the main axis, then repeatedly share remaining space, then distribute.
fn eui_linear(box: Layout, axis: String, extent: Number?, ds: List<Demand>) -> Axis {
    let gap = default(box.gap, 0);
    let gaps = max(0, len(ds) - 1) * gap;
    let base = map(ds, |d| eui_reserve(d, default(extent, 0)));
    let needed = sum(base) + gaps;
    let inner = default(extent, needed);
    let init = {widths: base, remaining: max(0, inner - needed)};
    let fills = filter(ds, |d| d.size.kind == "fill");
    let allocated = fold(
        fills,
        init,
        |a, unused| if a.remaining > 0 { eui_redistribute(ds, a) } else { a },
    );
    {
        inner: inner,
        sizes: allocated.widths,
        offsets: eui_positions(
            allocated.widths,
            gap,
            default(box.distribution, "start"),
            allocated.remaining,
        ),
        findings: eui_deficit(box, axis, base, gaps, needed - inner),
    }
}

/// The intrinsic contribution of a Fill on the cross axis is measured before stretching.
fn eui_intrinsic(d: Demand) -> Number {
    if d.size.kind == "fill" {
        eui_clamp(default(d.preferred, 0), d.size)
    } else {
        eui_reserve(d, 0)
    }
}

/// Stack and the cross axis of a linear container offer one rectangle to every child.
fn eui_shared(box: Layout, axis: String, extent: Number?, ds: List<Demand>) -> Axis {
    let inner = default(extent, fold(ds, 0, |n, d| max(n, eui_intrinsic(d))));
    let sizes = map(
        ds,
        |d| if d.size.kind == "fill" { eui_clamp(inner, d.size) } else { eui_reserve(d, inner) },
    );
    let mode = default(box.align, "start");
    let peak = fold(sizes, 0, |n, size| max(n, size));
    {
        inner: inner,
        sizes: sizes,
        offsets: map(sizes, |size| eui_offset(mode, max(0, inner - size))),
        findings: eui_deficit(box, axis, sizes, 0, peak - inner),
    }
}

/// A scroll viewport does not constrain its content on the scrolling axis.
fn eui_axis(box: Layout, axis: String, inset: Number, ds: List<Demand>) -> Axis {
    let scroll = box.kind == "scroll" && box.scroll_axis == axis;
    let linear = scroll || axis == "width" && box.kind == "row"
        || axis == "height" && box.kind == "column";
    let extent = if scroll || box[axis] == null { null } else { max(0, box[axis] - 2 * inset) };
    let issues = if extent == null { eui_unresolved(box, axis, ds, linear) } else { [] };
    if len(issues) > 0 {
        {inner: 0, sizes: [], offsets: [], findings: issues}
    } else if linear {
        eui_linear(box, axis, extent, ds)
    } else {
        eui_shared(box, axis, extent, ds)
    }
}
