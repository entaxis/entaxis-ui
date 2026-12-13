/// Browser observations for the integrated tutorial.
package tutorial-browser;
layer vendor;
use cdp, cdp-journey, boundary;

/// The matrix repeats the real book 24 ways. The last eight runs add two shots at phone width and
/// three independently authored books in both themes.
struct Sample {
    book: String,
    title: String,
    width: Int,
    scale: Int,
    direction: String,
    scheme: String,
    capture: Bool,
}

/// One matrix row and its expected accessible name.
fn tutorial_sample(i: Int) -> Sample {
    let n = floor(i / 2);
    let book = if i < 26 {
        "site"
    } else {
        ["hostile-label", "translated-label", "unbroken-label"][n - 13]
    };
    let titles = {
        site: "What entaxis is",
        "hostile-label": "\"><img src=x onerror=alert(1)> & 'chapter'",
        "translated-label": "فهم مساحة الحالات في Entaxis وكيفية \
            استكشاف كل انتقال ممكن والتحقق من نتائج \
            العمليات المختلفة",
        "unbroken-label": "AnUnbrokenChapterNameWithNoSpacesOrHyphensToAllowAnyOrdinaryLineBrea\
            ksAtAll",
    };
    {
        book: book,
        title: titles[book],
        width: if i < 24 { [320, 768, 1280][floor(i / 8)] } else if i < 26 { 375 } else { 320 },
        scale: if i < 24 { 1 + floor(mod(i, 8) / 4) } else if i >= 28 { 2 } else { 1 },
        direction: if i < 24 && mod(n, 2) == 1 || book == "translated-label" {
            "rtl"
        } else {
            "ltr"
        },
        scheme: if mod(i, 2) == 0 { "light" } else { "dark" },
        capture: n == 8 || n == 12,
    }
}

/// Once the first chapter has focus, each Tab must reach the next link in source order.
fn tutorial_tabs(f: Sample) -> List<Any> {
    let bind = from_entries(
        map(range(14), |i| {key: "focus" + str(i), value: "/nodeIds/" + str(i)}),
    );
    let cards = cdp_cmd(
        "list",
        "DOM.querySelectorAll",
        {nodeId: "$root", selector: ".cards > li .eui-card > a.card"},
        true,
    );
    cj_reach({role: "link", name: f.title}, true) + [cdp_over(cards, {bind: bind})]
        + flatten(
            map(
                range(14),
                |i| (if i == 0 { [] } else { cdp_press("Tab") })
                    + [
                        cdp_over(
                            cdp_cmd(
                                "focus",
                                "Accessibility.queryAXTree",
                                {nodeId: "$focus" + str(i), role: "link"},
                                true,
                            ),
                            {
                                check: {
                                    kind: "nodes",
                                    role: "link",
                                    min: 1,
                                    max: 1,
                                    focused: true,
                                },
                                abort: true,
                            },
                        ),
                    ],
            ),
        )
}

/// Check the visible keyboard ring, then activate the focused link and inspect its destination.
fn tutorial_activate(f: Sample) -> List<Any> {
    let target = {role: "link", name: f.title};
    cj_reach(target, true) + [
        cdp_over(
            cdp_cmd("ring", "CSS.getComputedStyleForNode", {nodeId: "$cssnode"}, true),
            {bind: {ring: "/computedStyle"}},
        ),
    ]
        + cdp_capture(str(f.width) + "-" + f.scheme)
        + cj_act({how: "press", target: target}, "keyboard", true)
        + [
            cdp_over(
                cdp_cmd("arrived", "Page.getNavigationHistory", {}, true),
                {check: {kind: "screen", path: "/site/what-is-entaxis.html"}},
            ),
        ]
        + cdp_query(
            "heading",
            f.title,
            {kind: "nodes", role: "heading", name: f.title, min: 1},
            true,
        )
}

/// Hit the padding near the corner, outside the label's own rectangle.
fn tutorial_corner(x: Number, y: Number) -> List<Any> {
    let point = {x: x + 12, y: y + 12, button: "left", clickCount: 1};
    [
        cdp_cmd("press", "Input.dispatchMouseEvent", put(point, "type", "mousePressed"), true),
        cdp_over(
            cdp_cmd(
                "release",
                "Input.dispatchMouseEvent",
                put(point, "type", "mouseReleased"),
                true,
            ),
            {wait: {method: "Page.lifecycleEvent", match: {name: "networkIdle"}}},
        ),
        cdp_over(
            cdp_cmd("arrived", "Page.getNavigationHistory", {}, true),
            {check: {kind: "screen", path: "/site/what-is-entaxis.html"}},
        ),
    ]
        + cdp_query(
            "heading",
            "What entaxis is",
            {kind: "nodes", role: "heading", name: "What entaxis is", min: 1},
            true,
        )
}

/// Use the platform's input and accessibility protocols. No script is injected.
fn tutorial_commands(f: Sample) -> List<Any> {
    let locale = if f.direction == "rtl" { "ar" } else { "en" };
    let inspect = [
        cdp_cmd("locale", "Emulation.setLocaleOverride", {locale: locale}, true),
        cdp_over(
            cdp_cmd("root", "DOM.getDocument", {depth: 0}, true),
            {bind: {doc: "/root/nodeId"}},
        ),
        cdp_over(
            cdp_cmd("html", "DOM.querySelector", {nodeId: "$doc", selector: "html"}, true),
            {bind: {html: "/nodeId"}},
        ),
        cdp_cmd(
            "dir",
            "DOM.setAttributeValue",
            {nodeId: "$html", name: "dir", value: f.direction},
            true,
        ),
        cdp_cmd(
            "lang",
            "DOM.setAttributeValue",
            {nodeId: "$html", name: "lang", value: locale},
            true,
        ),
        cdp_cmd(
            "scale",
            "DOM.setAttributeValue",
            {nodeId: "$html", name: "style", value: "font-size:" + str(f.scale * 100) + "%"},
            true,
        ),
        cdp_over(
            cdp_cmd(
                "card",
                "DOM.querySelector",
                {nodeId: "$doc", selector: ".cards > li > .eui-card[data-eui=chapter]"},
                true,
            ),
            {bind: {wrapper: "/nodeId"}},
        ),
        cdp_over(
            cdp_cmd(
                "list",
                "DOM.querySelectorAll",
                {nodeId: "$doc", selector: ".cards > li > .eui-card > a.card"},
                true,
            ),
            {bind: {links: "/nodeIds", card: "/nodeIds/0"}},
        ),
        cdp_over(
            cdp_cmd(
                "names",
                "Accessibility.queryAXTree",
                {nodeId: "$card", role: "link", accessibleName: f.title},
                true,
            ),
            {
                bind: {accessible: "/nodes/0"},
                check: {kind: "nodes", role: "link", name: f.title, min: 1, max: 1},
            },
        ),
        cdp_over(
            cdp_cmd("structure", "DOM.describeNode", {nodeId: "$wrapper", depth: 3}, true),
            {bind: {container: "/node", anchor: "/node/children/1"}},
        ),
        cdp_over(
            cdp_cmd("width", "Page.getLayoutMetrics", {}, true),
            {bind: {pageWidth: "/cssContentSize/width"}},
        ),
        cdp_over(
            cdp_cmd(
                "geometry",
                "DOMSnapshot.captureSnapshot",
                {computedStyles: cdp_snapshot_styles() + ["direction"]},
                true,
            ),
            {bind: {document: "/documents/0", strings: "/strings"}},
        ),
    ];
    cdp_viewport(f.width, 900, f.scheme, "reduce") + inspect
        + (if f.capture {
            tutorial_activate(f)
        } else if f.book == "site" && f.width == 320 && f.scale == 1 && f.direction == "ltr" {
            if f.scheme == "light" {
                tutorial_tabs(f)
            } else {
                [
                    cdp_cmd("scroll", "DOM.scrollIntoViewIfNeeded", {nodeId: "$wrapper"}, true),
                    cdp_over(
                        cdp_cmd("corner", "DOM.getBoxModel", {nodeId: "$wrapper"}, true),
                        {bind: {left: "/model/border/0", top: "/model/border/1"}},
                    ),
                ]
            }
        } else {
            []
        })
}

/// The measured text has area and stays within both the card and the viewport.
fn tutorial_visible(box: List<Number>, card: List<Number>, width: Int) -> Bool {
    box[0] >= -1 && box[2] > 0 && box[3] > 0 && box[0] + box[2] <= width + 1
        && box[0] >= card[0] - 1
        && box[0] + box[2] <= card[0] + card[2] + 1
        && box[1] >= card[1] - 1
        && box[1] + box[3] <= card[1] + card[3] + 1
}

/// Get each run's own text, measured width and resolved contrast.
fn tutorial_run(span: Any, d: Any) -> Any {
    let n = d.byback[str(span.children[0].backendNodeId)];
    let box = d.bounds[d.lay[str(n)]];
    let contrast = cdp_text_contrast(d, n);
    {
        text: cdp_string(d, d.values[n]),
        single: span.nodeName == "SPAN" && len(span.children) == 1
            && span.children[0].nodeType == 3,
        box: box,
        contrast: contrast.detail,
        readable: contrast.ok && !contrast.unread,
        size: parse_number(replace(cdp_styled(d, n)["font-size"], "px", "")),
    }
}

/// The first link must be a single native control with four ordered text runs.
fn tutorial_observe(f: Sample, v: Any) -> Any {
    let d = cdp_snapshot_of({documents: [v.document], strings: v.strings});
    let node = d.lay[str(d.byback[str(v.container.backendNodeId)])];
    let runs = map(
        v.container.children,
        |child| tutorial_run(if child.nodeName == "A" { child.children[0] } else { child }, d),
    );
    let expected = [
        "01",
        f.title,
        if f.book == "site" {
            "Entaxis is a language for describing systems so that the description can be \
                checked, run and realized."
        } else {
            "Read the chapter."
        },
        if f.book == "site" { "4 min read" } else { "1 min read" },
    ];
    let href = if f.book == "site" { "what-is-entaxis.html" } else { "a.html" };
    let ring = if f.capture {
        from_entries(
            map(
                filter(v.ring, |s| startswith(s.name, "outline-")),
                |s| {key: s.name, value: s.value},
            ),
        )
    } else {
        {}
    };
    let checks = {
        link: v.accessible.name.value == f.title && v.accessible.role.value == "link"
            && v.accessible.backendDOMNodeId == v.anchor.backendNodeId,
        attrs: v.anchor.attributes == ["class", "card", "href", href, "aria-label", f.title]
            && len(v.anchor.children) == 1,
        cards: len(v.links) == (if f.book == "site" { 14 } else { 2 }),
        order: pluck(runs, "text") == expected && all(runs, |r| r.single),
        contrast: all(runs, |r| r.readable),
        scale: abs(runs[1].size - 1.28 * 16 * f.scale) < 0.1,
        direction: cdp_string(d, d.styles[node][6]) == f.direction,
        readable: all(runs, |r| tutorial_visible(r.box, d.bounds[node], f.width)),
        separated: all(range(3), |i| runs[i].box[1] + runs[i].box[3] <= runs[i + 1].box[1] + 1),
        focus: !f.capture || ring["outline-width"] == "2px" && ring["outline-style"] == "solid",
        overflow: v.pageWidth <= f.width + 1,
    };
    {
        checks: checks,
        ring: ring,
        box: d.bounds[node],
        pageWidth: v.pageWidth,
        runs: runs,
        ok: all(values(checks), |x| x),
    }
}

#[domain(cdp::cdp), extends(cdp::Driver)]
system Browser {
    params {
        live: Bool = false;
        sample: Int = 2;
    }

    state {
        passed: Bool = false;
    }

    operation inspect() {
        let r = cdp_start(
            state.exec,
            "tutorial",
            tutorial_commands(tutorial_sample(params.sample)),
        );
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

    operation destination() {
        let cmds = if params.live && params.sample == 1 && len(state.exec.failures) == 0 {
            tutorial_corner(state.exec.vars.left, state.exec.vars.top)
        } else {
            [cdp_cmd("destination", "Page.getNavigationHistory", {}, true)]
        };
        let r = cdp_start(state.exec, "destination", cmds);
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

    operation record() answers { ok: Bool }
        via boundary::fs_write {
            path: params.home + "/observed.json",
            content: to_json(
                {
                    format: "ui-evidence/1",
                    browser: state.release,
                    fixture: tutorial_sample(params.sample),
                    observed: tutorial_observe(tutorial_sample(params.sample), state.exec.vars),
                    destination: replace(state.exec.vars.url, state.base, ""),
                    errors: state.exec.failures,
                    shots: state.exec.shots,
                },
            ),
        }
    {
        update {
            passed: answer.ok
                && tutorial_observe(tutorial_sample(params.sample), state.exec.vars).ok,
        }
    }

    scenario card {
        given {
            params: {
                server: [
                    "entaxis-systems",
                    "serve-page",
                    "../../build/tutorial/observed",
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
            line: "serving tutorial at http://127.0.0.1:7431/",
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
        step navigate(path: tutorial_sample(params.sample).book + "/index.html");
        step settle(
            closed: false,
            failure: "",
            text: cdp_replay(state.exec, cdp_recorded("")),
        ) until state.exec.idle;
        step inspect();
        step settle(
            closed: false,
            failure: "",
            text: cdp_replay(state.exec, cdp_recorded("")),
        ) until state.exec.idle;
        step destination();
        step settle(
            closed: false,
            failure: "",
            text: cdp_replay(state.exec, cdp_recorded("")),
        ) until state.exec.idle;
        step stop(exit: 0);
        step stop_server(exit: 0);
        step record() when params.live && len(state.exec.failures) == 0 answers { ok: true };
        expect {
            state.exec.failures == [];
            !params.live || state.passed;
        }
    }
}
