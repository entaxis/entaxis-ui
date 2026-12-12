/// Paint measured rectangles from a checked sibling group. No flexbox approximation.
package entaxis-layout-web;
use entaxis-ui-layout;

/// A leaf cell carries only its escaped string, class and measured style.
struct Cell {
    tag: String,
    attrs: Map<String, String>,
    kids: List<String>,
}

/// One measured node ready to embed in an enclosing web document.
struct CellGroup {
    tag: String,
    attrs: Map<String, String>,
    kids: List<Cell>,
}

/// Stage scale is the device scale at which the target was compiled.
fn eui_frame_style(f: entaxis-ui-layout::Frame, scale: Number) -> String {
    let edge = eui_snap(f, scale);
    "position:absolute;box-sizing:border-box;left:" + str(edge.x) + "px;top:" + str(edge.y)
        + "px;width:"
        + str(edge.width)
        + "px;height:"
        + str(edge.height)
        + "px;z-index:"
        + str(edge.z)
}

examples eui_frame_style {
    case(
        {x: 1.2, y: 4, width: 44.2, height: 8, z: 2, id: "cell"},
        1,
    ) => "position:absolute;box-sizing:border-box;left:1px;top:4px;width:44px;height:8px;z-inde\
             x:2";
}

/// Scroll never offers a definite main extent to a fill. Only the viewport scrolls.
fn eui_viewport_style(box: entaxis-ui-layout::Layout, r: entaxis-ui-layout::Result,
    scale: Number) -> String {
    let policy = default(box.overflow, "visible");
    let overflow = if box.kind == "scroll" {
        if box.scroll_axis == "height" {
            "overflow-y:auto;overflow-x:hidden"
        } else {
            "overflow-x:auto;overflow-y:hidden"
        }
    } else if policy == "scroll" {
        "overflow:auto"
    } else if policy == "clip" || policy == "ellipsis" {
        "overflow:hidden"
    } else {
        "overflow:visible"
    };
    "position:relative;isolation:isolate;width:" + str(round(r.width * scale) / scale)
        + "px;height:"
        + str(round(r.height * scale) / scale)
        + "px;direction:"
        + default(box.direction, "ltr")
        + ";"
        + overflow
}

/// Static cells keep text in the DOM. An ellipsis is only a paint policy.
fn eui_layout_node(box: entaxis-ui-layout::Layout, r: entaxis-ui-layout::Result,
    labels: Map<String, String>, scale: Number) -> CellGroup? {
    let ellipsis = box.overflow == "ellipsis";
    if scale <= 0 || any(r.findings, |x| x.code != "UI102")
        || !all(r.frames, |f| has(labels, f.id)) {
        null
    } else {
        {
            tag: "div",
            attrs: {id: box.id, class: "layout", style: eui_viewport_style(box, r, scale)},
            kids: map(
                r.frames,
                |f| {
                    tag: "span",
                    attrs: {
                        id: box.id + "-" + f.id,
                        class: "cell cell-" + str(f.z),
                        style: eui_frame_style(f, scale)
                            + (if ellipsis {
                                ";white-space:nowrap;overflow:hidden;text-overflow:ellipsis"
                            } else {
                                ""
                            }),
                    },
                    kids: [labels[f.id]],
                },
            ),
        }
    }
}

/// Draw the checked group as markup in one escaping pass.
fn eui_layout_cells(box: entaxis-ui-layout::Layout, r: entaxis-ui-layout::Result,
    labels: Map<String, String>, scale: Number) -> String? {
    let node = eui_layout_node(box, r, labels, scale);
    if node == null { null } else { html(node) }
}

/// Negative assertions on input and presentation independent of the browser.
fn eui_layout_cell_sample(text: String, clip: Bool) -> String? {
    let box = {
        id: "read",
        kind: "row",
        width: 88,
        height: 24,
        overflow: if clip { "clip" } else { "ellipsis" },
    };
    let r = eui_layout(
        box,
        [
            {
                id: "sample",
                preferred_width: if clip { 92 } else { 88 },
                preferred_height: 24,
                required: true,
            },
        ],
    );
    eui_layout_cells(box, r, {sample: text}, 1)
}

examples eui_layout_cell_sample {
    case("Open", true) => null;
    case(
        "<tag>",
        false,
    ) => "<div id=\"read\" class=\"layout\" \
             style=\"position:relative;isolation:isolate;width:88px;height:24px;direction:ltr;o\
             verflow:hidden\"><span id=\"read-sample\" class=\"cell cell-0\" \
             style=\"position:absolute;box-sizing:border-box;left:0px;top:0px;width:88px;height\
             :24px;z-index:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis\">&lt;ta\
             g&gt;</span></div>";
}
