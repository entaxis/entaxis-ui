systems 2

part entaxis-ui-layout;

/// Check units and bounds before the solver sees a request.
fn eui_size_valid(s: Size?) -> Bool {
    if s == null {
        true
    } else {
        let low = default(s.min, 0);
        low >= 0 && default(s.max, low) >= low
            && (if s.kind == "fixed" {
                s.value != null && eui_clamp(s.value, s) == s.value
            } else if s.kind == "fraction" {
                s.value != null && s.value >= 0 && s.value <= 1
            } else if s.kind == "fill" {
                default(s.value, 1) > 0
            } else {
                s.kind == "hug" && s.value == null
            })
    }
}

/// A measurement corresponds to a single offered width.
fn eui_child_valid(c: Child) -> Bool {
    let ms = default(c.measurements, []);
    c.id != "" && eui_size_valid(c.width) && eui_size_valid(c.height)
        && default(c.preferred_width, 0) >= 0
        && default(c.preferred_height, 0) >= 0
        && len(set(pluck(ms, "width"))) == len(ms)
        && all(ms, |m| m.width >= 0 && m.height >= 0)
}

/// The initial profile supports horizontal writing in either inline direction.
fn eui_box_problems(box: Layout, cs: List<Child>) -> List<Finding> {
    let unsupported = !contains(["row", "column", "stack", "scroll"], box.kind)
        || default(box.writing, "horizontal-tb") != "horizontal-tb"
        || !contains(["ltr", "rtl"], default(box.direction, "ltr"))
        || !contains(["visible", "scroll", "clip", "ellipsis"], default(box.overflow, "visible"))
        || !contains(["start", "center", "end"], default(box.align, "start"))
        || !contains(
            ["start", "center", "end", "space-between"],
            default(box.distribution, "start"),
        );
    let invalid = box.id == "" || default(box.gap, 0) < 0 || default(box.padding, 0) < 0
        || default(box.border, 0) < 0
        || default(box.width, 0) < 0
        || default(box.height, 0) < 0
        || box.kind == "scroll"
            && (!contains(["width", "height"], box.scroll_axis) || box[box.scroll_axis] == null);
    let bad = filter(cs, |c| !eui_child_valid(c));
    if unsupported {
        [
            {
                code: "UI401",
                parent: box.id,
                axis: "",
                path: [box.id],
                correction: "Choose a supported horizontal layout and overflow policy.",
            },
        ]
    } else if invalid || len(bad) > 0 {
        [
            {
                code: "UI100",
                parent: box.id,
                axis: "",
                path: [box.id] + pluck(bad, "id"),
                correction: "Use valid sizes and bounds and give Scroll a definite viewport.",
            },
        ]
    } else if len(set(pluck(cs, "id"))) != len(cs) {
        [
            {
                code: "UI012",
                parent: box.id,
                axis: "",
                path: [box.id],
                correction: "Choose unique child identities.",
            },
        ]
    } else {
        []
    }
}

/// Text goes back to the measuring target once its width is known.
fn eui_measured_height(c: Child, width: Number) -> Number? {
    let m = find(default(c.measurements, []), |x| abs(x.width - width) < 0.0000001);
    if m == null { c.preferred_height } else { m.height }
}

/// Keep identity and z-order independent of the reading direction.
fn eui_frame(box: Layout, child: Child, inset: Number, x: Axis, y: Axis, i: Int) -> Frame {
    let rtl = default(box.direction, "ltr") == "rtl";
    let right = default(box.width, x.inner + 2 * inset) - inset;
    {
        id: child.id,
        x: if rtl { right - x.offsets[i] - x.sizes[i] } else { inset + x.offsets[i] },
        y: inset + y.offsets[i],
        width: x.sizes[i],
        height: y.sizes[i],
        z: i,
    }
}

/// A required action cannot be clipped or ellipsized out of reach.
fn eui_clip_problems(box: Layout, cs: List<Child>, frames: List<Frame>, width: Number,
    height: Number) -> List<Finding> {
    let clip = contains(["clip", "ellipsis"], box.overflow) && box.kind != "scroll";
    let clip_x = clip || box.kind == "scroll" && box.scroll_axis == "height";
    let clip_y = clip || box.kind == "scroll" && box.scroll_axis == "width";
    let hidden = filter(
        frames,
        |f| default(if(f.z < len(cs), cs[f.z], null).required, false)
            && (f.width <= 0 || f.height <= 0
                || clip_x && (f.x < -0.0000001 || f.x + f.width > width + 0.0000001)
                || clip_y && (f.y < -0.0000001 || f.y + f.height > height + 0.0000001)),
    );
    map(
        hidden,
        |f| {
            code: "UI104",
            parent: box.id,
            axis: "",
            path: [box.id, f.id],
            correction: "Make the action reachable or choose scrolling.",
        },
    )
}

/// Invalid input and cycles carry no usable geometry.
fn eui_reject_layout(box: Layout, issues: List<Finding>) -> Result {
    {
        width: max(0, default(box.width, 0)),
        height: max(0, default(box.height, 0)),
        frames: [],
        findings: issues,
    }
}

/// Resolve width first, then use measured text heights for the block axis.
fn eui_place_layout(box: Layout, cs: List<Child>, inset: Number, x: Axis) -> Result {
    let indices = range(len(cs));
    let missing = filter(
        indices,
        |i| len(default(if(i < len(cs), cs[i], null).measurements, [])) > 0
            && !any(cs[i].measurements, |m| abs(m.width - x.sizes[i]) < 0.0000001),
    );
    let y = eui_axis(
        box,
        "height",
        inset,
        map(indices, |i| eui_demand(cs[i], "height", eui_measured_height(cs[i], x.sizes[i]))),
    );
    let width = default(box.width, x.inner + 2 * inset);
    let height = default(box.height, y.inner + 2 * inset);
    if len(missing) > 0 {
        eui_reject_layout(
            box,
            map(
                missing,
                |i| {
                    code: "UI105",
                    parent: box.id,
                    axis: "width",
                    path: [box.id, cs[i].id],
                    correction: "Supply a measurement at the allocated width.",
                    reservations: [x.sizes[i]],
                },
            ),
        )
    } else if len(y.sizes) != len(cs) {
        eui_reject_layout(box, x.findings + y.findings)
    } else {
        let frames = map(indices, |i| eui_frame(box, cs[i], inset, x, y, i));
        {
            width: width,
            height: height,
            frames: frames,
            findings: x.findings + y.findings + eui_clip_problems(box, cs, frames, width, height),
        }
    }
}

/// Lay out one sibling group. Validate before measuring and preserve reservations on deficit.
fn eui_layout(box: Layout, children: List<Child>) -> Result {
    let issues = if len(children) > 1024 {
        [
            {
                code: "UI106",
                parent: box.id,
                axis: "",
                path: [box.id],
                correction: "Limit a layout group to 1024 children.",
            },
        ]
    } else {
        eui_box_problems(box, children)
    };
    let inset = default(box.padding, 0) + default(box.border, 0);
    if len(issues) > 0 {
        eui_reject_layout(box, issues)
    } else {
        let x = eui_axis(
            box,
            "width",
            inset,
            map(children, |c| eui_demand(c, "width", c.preferred_width)),
        );
        if len(x.sizes) != len(children) {
            eui_reject_layout(box, x.findings)
        } else {
            eui_place_layout(box, children, inset, x)
        }
    }
}

/// Round boundary coordinates together on a declared physical scale.
fn eui_snap(f: Frame, scale: Number) -> Frame {
    let x = round(f.x * scale);
    let y = round(f.y * scale);
    {
        id: f.id,
        x: x / scale,
        y: y / scale,
        width: (round((f.x + f.width) * scale) - x) / scale,
        height: (round((f.y + f.height) * scale) - y) / scale,
        z: f.z,
    }
}
