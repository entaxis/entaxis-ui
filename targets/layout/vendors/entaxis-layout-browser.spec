/// Observe box geometry over the browser protocol without executing page scripts.
package entaxis-layout-browser;
layer vendor;
use cdp, entaxis-layout-cases, entaxis-layout-gallery;

/// Absolute CSS-pixel rectangle, including the paint order in this frame.
struct Rectangle {
    bounds: List<Number>,
    paint: Int,
}

/// One measured entry per named child.
struct ObservedBox {
    id: String,
    edges: List<Number>,
    paint: Int,
}

/// Independent physical tolerance and a paint order check on overlapping children.
struct Geometry {
    fixture: String,
    expected: List<entaxis-layout-cases::ExpectedBox>,
    observed: List<ObservedBox>,
    result: String,
}

/// DOMSnapshot supplies CSS-pixel rectangles and paint order in a single frame.
fn layout_snapshot() -> List<Any> {
    [
        cdp_over(
            cdp_cmd(
                "geometry",
                "DOMSnapshot.captureSnapshot",
                {computedStyles: [], includePaintOrder: true},
                true,
            ),
            {
                bind: {
                    nodes: "/documents/0/nodes",
                    layout: "/documents/0/layout",
                    strings: "/strings",
                },
            },
        ),
    ]
}

/// A protocol node has pairs of indices into the document string table.
fn layout_name(attributes: List<Int>, strings: List<String>) -> String {
    let pairs = range(floor(len(attributes) / 2));
    let at = find(pairs, |i| strings[attributes[i * 2]] == "id");
    if at == null { "" } else { strings[attributes[at * 2 + 1]] }
}

/// Join the layout records to their DOM identities without reading markup.
fn layout_boxes(v: Any) -> Map<String, Rectangle> {
    let names = map(v.nodes.attributes, |xs| layout_name(xs, v.strings));
    let idx = v.layout.nodeIndex;
    let entries = filter(range(len(idx)), |i| names[idx[i]] != "");
    from_entries(
        map(
            entries,
            |i| [names[idx[i]], {bounds: v.layout.bounds[i], paint: v.layout.paintOrders[i]}],
        ),
    )
}

/// Edges relative to each independent parent, including partially scrolled diagrams.
fn layout_edges(p: Rectangle, c: Rectangle) -> List<Number> {
    let x = c.bounds[0] - p.bounds[0];
    let y = c.bounds[1] - p.bounds[1];
    [x, y, x + c.bounds[2], y + c.bounds[3]]
}

/// Missing rectangles are evidence failures. A later Stack child must paint above the earlier one.
fn layout_observe(sample: entaxis-layout-cases::LayoutCase,
    boxes: Map<String, Rectangle>) -> Geometry {
    let name = sample.box.id;
    let expected = sample.expected;
    let seen = filter(expected, |e| has(boxes, name) && has(boxes, name + "-" + e.id));
    let observed = map(
        seen,
        |e| {
            let b = boxes[name + "-" + e.id];
            {id: e.id, edges: layout_edges(boxes[name], b), paint: b.paint}
        },
    );
    let valid = len(expected) > 0 && len(observed) == len(expected)
        && all(
            range(len(expected)),
            |i| eui_edges_match(observed[i].edges, expected[i].edges, 1)
                && (sample.box.kind != "stack" || i == 0
                    || observed[i].paint > observed[i - 1].paint),
        );
    {
        fixture: name,
        expected: expected,
        observed: observed,
        result: if valid { "pass" } else { "fail" },
    }
}

/// Inject browser observations independent of the renderer to test the rejection paths.
fn layout_probe(missing: Bool, drift: Number, paint: Int) -> String {
    let sample = find(eui_layout_cases(), |s| s.box.id == "stack");
    let base = {
        stack: {bounds: [20, 100, 296, 88], paint: 0},
        "stack-base": {bounds: [28, 108, 280, 72], paint: 3},
    };
    let boxes = if missing {
        base
    } else {
        merge(base, {"stack-above": {bounds: [108 + drift, 124, 120, 40], paint: paint}})
    };
    layout_observe(sample, boxes).result
}

examples layout_probe {
    case(false, 0, 4) => "pass";
    case(false, 1, 4) => "pass";
    case(false, -1.01, 4) => "fail";
    case(false, 0, 3) => "fail";
    case(false, 0, 2) => "fail";
    case(true, 0, 4) => "fail";
}

/// Per-case findings come directly from the browser's recorded frame.
fn layout_results(v: Any) -> List<Geometry> {
    let boxes = layout_boxes(v);
    map(eui_layout_cases(), |sample| layout_observe(sample, boxes))
}

/// A live observation names its compiler, platform, viewport, driver and artifact digest.
fn layout_record(run: Any) -> Any {
    let params = run.params;
    {
        format: "ui-evidence/1",
        target: "web-static",
        toolchain: run.build,
        source: run.world,
        build: sha256(to_json([layout_gallery(), layout_gallery_style()])),
        files: {
            "index.html": sha256(layout_gallery() + "\n"),
            "layout.css": sha256(layout_gallery_style() + "\n"),
        },
        started: run.started,
        last_call: last(run.calls).t,
        driver: run.process,
        environment: {
            width: params.width,
            height: params.height,
            scale: 1,
            scheme: params.scheme,
            browser: run.final.release,
            platform: params.platform,
            locale: "en",
            policy: "one pixel per edge",
            font: "system-ui, ui-monospace",
        },
        cases: layout_results(run.final.exec.vars),
        artifacts: run.final.exec.shots,
    }
}

/// The real run writes measured bounds. A dry run only exercises the protocol and its refusals.
#[domain(cdp::cdp), extends(cdp::Driver)]
system Browser {
    params {
        live: Bool = false;
        platform: String = "unknown";
    }

    operation inspect() {
        let r = cdp_start(state.exec, "geometry", layout_snapshot());
        require state.stream > 0 && state.exec.idle;
        if r.send != null {
            emit command {stream: state.stream, text: r.send};
            update {
                exec: r.exec,
            }
        }
        update {
            exec: r.exec,
        }
    }

    scenario geometry {
        given {
            params: {
                server: [
                    "entaxis-systems",
                    "serve-page",
                    "build/layout/site",
                    "--addr",
                    "127.0.0.1:0",
                ],
            },
        }
        step find(
            found: true,
            kind: "file",
            size: 1,
        ) until state.program != "" || state.tried >= len(params.browsers) * len(params.dirs);
        step serve(
            process: 1,
            line: "serving geometry at http://127.0.0.1:7431/",
            failure: "",
        );
        step launch(
            process: 2,
            line: "DevTools listening on ws://127.0.0.1:41229/devtools/browser/b1",
            failure: "",
        );
        step pin(failure: "", response: cdp_release_answer(params.version));
        step connect(stream: 3, failure: "");
        step open();
        step settle(
            closed: false,
            failure: "",
            text: cdp_replay(state.exec, cdp_recorded("")),
        ) until state.exec.idle;
        step navigate(path: "index.html");
        step settle(
            closed: false,
            failure: "",
            text: cdp_replay(state.exec, cdp_recorded("")),
        ) until state.exec.idle;
        step inspect() expect {
            !state.exec.idle;
            state.exec.label == "geometry";
            last(events).event == "command";
        };
        step settle(
            closed: false,
            failure: "",
            text: cdp_replay(state.exec, cdp_recorded("")),
        ) until state.exec.idle;
        step expect_no_horizontal_scroll();
        step settle(
            closed: false,
            failure: "",
            text: cdp_replay(state.exec, cdp_recorded("")),
        ) until state.exec.idle;
        step capture(name: "layout-" + str(params.width) + "-" + params.scheme);
        step settle(
            closed: false,
            failure: "",
            text: cdp_replay(state.exec, cdp_recorded("")),
        ) until state.exec.idle;
        step stop(exit: 0);
        step stop_server(exit: 0);
        expect {
            state.exec.failures == [];
            state.process == 0 && state.server == 0;
            state.exec.idle;
            state.tried > 0;
            !params.live || len(state.exec.shots) == 1;
            !params.live || state.exec.console == [];
            !params.live || all(layout_results(state.exec.vars), |row| row.result == "pass");
        }
    }

    explore {
        actions: ["inspect"];
        depth: 2;
    }
}
