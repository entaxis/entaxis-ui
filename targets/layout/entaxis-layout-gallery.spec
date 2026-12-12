/// The visual form of the independently specified geometry fixtures.
package entaxis-layout-gallery;
use entaxis-layout-cases, entaxis-layout-web, entaxis-ui-layout;

/// Exact measured dimensions below a vertical layout, or inline shares in a horizontal one.
fn layout_caption(f: entaxis-ui-layout::Frame) -> String {
    if f.width == 0 { "" } else { str(round(f.width * 100) / 100) }
}

/// Ordered cells with source identity and descriptive labels.
fn layout_diagram(sample: entaxis-layout-cases::LayoutCase) -> String {
    let box = sample.box;
    let r = eui_layout(box, sample.children);
    let labels = from_entries(
        map(r.frames, |f| [f.id, if box.id == "stack" { f.id } else { layout_caption(f) }]),
    );
    let cells = eui_layout_node(box, r, labels, 1);
    let extra = if len(r.findings) == 0 {
        ""
    } else {
        " · " + r.findings[0].code + " · " + str(r.findings[0].deficit) + " over"
    };
    html(
        {
            tag: "section",
            kids: [
                {
                    tag: "h2",
                    kids: [
                        sample.title,
                        {tag: "small", kids: [str(r.width) + " × " + str(r.height) + extra]},
                    ],
                },
                {
                    tag: "div",
                    attrs: {
                        class: "canvas",
                        tabindex: "0",
                        role: "group",
                        "aria-label": sample.title,
                    },
                    kids: [cells],
                },
            ],
        },
    )
}

/// Responsive, local-only geometry report. Long examples can scroll within their canvas.
fn layout_gallery() -> String {
    let cases = eui_layout_cases();
    if !all(cases, |s| eui_geometry_matches(s)) {
        ""
    } else {
        replace(
            "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n<meta \
                name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n<title>Layout \
                in logical units · Entaxis UI</title>\n<link rel=\"icon\" \
                href=\"data:,\">\n<link rel=\"stylesheet\" \
                href=\"layout.css\">\n</head>\n<body>\n<header><strong>Entaxis \
                UI</strong><span>Geometry / 01</span></header>\n<main>\n<h1>Layout in logical \
                units</h1>\n<p>Bars show allocated widths. Scroll any wide diagram to see every \
                bar.</p>\n<article>{diagrams}</article>\n</main>\n<footer>Entaxis UI · Static \
                web · 1 CSS pixel per unit</footer>\n</body>\n</html>",
            "{diagrams}",
            join_with(map(cases, |s| layout_diagram(s)), ""),
        )
    }
}

/// All measurements inside a diagram are emitted by the layout target.
fn layout_gallery_style() -> String {
    "\n:root {\n  color-scheme: light;\n  --ground: #f5f6f7;\n  --ink: #172436;\n  --quiet: \
        #495872;\n  --paper: #fff;\n  --line: #cbd4df;\n  --accent: #284ab8;\n  --on-accent: \
        #fff;\n  --grid: #e2e8f4;\n  --soft: #dce5ff;\n  --xs: 4px;\n  --sm: 8px;\n  --md: \
        16px;\n  --lg: 24px;\n  --xl: 32px;\n  --mono: ui-monospace, monospace;\n  --detail: \
        .875rem;\n  --body: 1rem;\n  --title: 1.25rem;\n  --display: clamp(2rem, 5vw, \
        3.125rem);\n}\n@media (prefers-color-scheme: dark) {\n  :root {\n    color-scheme: \
        dark;\n    --ground: #11151e;\n    --ink: #eef4ff;\n    --quiet: #b6c3dc;\n    --paper: \
        #191f2a;\n    --line: #3a4864;\n    --accent: #adc2ff;\n    --on-accent: #101933;\
        \n    --grid: #2b3447;\n    --soft: #2a417b;\n  }\n}\n* { box-sizing: border-box }\nbody \
        {\n  margin: auto;\n  padding: var(--lg) var(--md);\n  max-width: 1072px;\n  background: \
        var(--ground);\n  color: var(--ink);\n  font: var(--body)/1.5 system-ui, \
        sans-serif;\n}\nheader, h2 { display: flex; align-items: baseline; flex-wrap: wrap; gap: \
        var(--xs); justify-content: space-between }\nheader { padding-bottom: var(--md); \
        border-bottom: 1px solid var(--line) }\nheader strong { color: var(--accent) }\nheader \
        span, small, footer { font: var(--detail)/1.5 var(--mono); color: var(--quiet) }\nh1 { \
        margin: var(--xl) 0 var(--sm); font-size: var(--display); line-height: 1.2; \
        letter-spacing: -.04em }\np { max-width: 65ch; margin: 0 0 var(--lg); color: \
        var(--quiet) }\narticle { display: grid; grid-template-columns: minmax(0, 1fr); gap: \
        var(--md) }\nsection { padding: var(--md); border: 1px solid var(--line); background: \
        var(--paper); border-radius: var(--md) }\nh2 { margin: 0 0 var(--md); font-size: \
        var(--title); line-height: 1.2 }\n.canvas {\n  overflow: auto;\n  background: \
        repeating-linear-gradient(90deg, var(--grid) 0 1px, transparent 1px \
        var(--md));\n}\n.canvas:focus-visible { outline: 2px solid var(--accent); \
        outline-offset: var(--xs) }\n.layout { box-shadow: inset 0 0 0 1px var(--line) }\n.cell \
        {\n  display: grid;\n  place-items: center;\n  font: 600 var(--body)/1.2 var(--mono);\
        \n  background: var(--soft);\n  color: var(--ink);\n  border-radius: \
        var(--sm);\n}\n.cell-1 { background: var(--accent); color: var(--on-accent) }\n.cell-2 { \
        background: var(--ink); color: var(--paper) }\n#stack-base { justify-items: start; \
        text-indent: var(--md) }\nfooter { margin-top: var(--lg) }\n@media (max-width: 719px) \
        {\n  #L01 .cell, #L02 .cell { justify-items: start; text-indent: var(--md) }\n}\n@media \
        (min-width: 720px) {\n  article { grid-template-columns: repeat(2, minmax(0, 1fr)) }\
        \n  section:nth-child(-n+2) { grid-column: 1 / -1 }\n}\n"
}
