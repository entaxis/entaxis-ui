/// Focused examples of the typed page authoring contract. No catalog dependencies.
package entaxis-ui-author-tests;
use entaxis-ui, entaxis-ui-jsx, entaxis-ui-author;

/// Data the template may read.
struct Entry {
    slug: String,
    title: String,
    href: String,
}

/// Bind the actual parsed component and a public data row.
fn author_books(ready: Bool, rows: List<Entry>) -> entaxis-ui-author::JsxResult {
    jsx_project(
        [
            decl("component:entaxis-ui-author-tests/Books"),
            decl("component:entaxis-ui-author-tests/BookTitle"),
        ],
        "Books",
        {title: "A & B", ready: ready, rows: rows},
        {layouts: [], hosts: [], includes: {}},
    )
}

/// Run with arbitrary titles and a keyed reorder.
fn author_observe() -> Bool {
    let a = {slug: "a", title: "First", href: "first.html"};
    let b = {slug: "b", title: "Second", href: "second.html"};
    let first = author_books(true, [a, b]);
    let second = author_books(true, [b, a]);
    let empty = author_books(false, [a, a]);
    first.code == "" && second.code == "" && empty.code == ""
        && pluck(first.root.children, "id") == ["title", "_k1_a_nopen", "_k1_b_nopen"]
        && first.root.children[0].text == "Read A & B!"
        && first.root.children[1] == second.root.children[2]
        && first.root.children[2].href == "second.html"
        && empty.root.children[1].text == "Check back later"
        && author_books(true, [a, a]).code == "UI012"
        && author_books(true, [put(b, "href", "https://example.test/")]).code == "UI001"
}

examples author_observe {
    case() => true;
}

/// Exercise declarations supplied by the compiler, including the unselected arm. An absent include
/// in an unselected arm is data, checked only when the arm is chosen.
fn author_inactive(node: Any) -> String {
    let choice = {if: "show", then: [node], else: [{Text: {id: "ok", children: ["ok"]}}]};
    let component = {name: "Choice", args: {show: "Bool"}, template: [choice]};
    let r = jsx_project(
        [component],
        "Choice",
        {show: false},
        {layouts: [], hosts: [], includes: {}},
    );
    if r.code != "" && has(r, "root") { "partial" } else { r.code }
}

examples author_inactive {
    case({Link: {id: "bad", href: "unsafe.test", children: ["bad"]}}) => "UI001";
    case({Host: {id: "guest", name: "unsupported"}}) => "UI401";
    case({Text: {id: "price", children: ["{fn_call()}"]}}) => "UI001";
    case({Column: {id: "sheet", layout: "unavailable"}}) => "UI401";
    case({Include: {name: "unselected"}}) => "";
    case({Unknown: null}) => "UI401";
    case("bare string") => "UI001";
}

/// A keyed include must agree with the identity of the supplied subtree.
fn author_include(key: String, id: String) -> String {
    let list = {each: "rows", as: "it", children: [{Include: {name: "card", key: "{it}"}}]};
    let sheet = {name: "Sheet", args: {rows: "List<String>"}, template: [list]};
    let includes = {card: {id: id, kind: "Text", text: "Read"}};
    jsx_project(
        [sheet],
        "Sheet",
        {rows: [key]},
        {layouts: [], hosts: [], includes: includes},
    ).code
}

examples author_include {
    case("card", "card") => "";
    case("card", "other") => "UI012";
    case("other", "card") => "UI012";
}

/// Malformed, cyclic and exhausted inputs cannot publish a partial page.
fn author_stop() -> Bool {
    let target = {layouts: [], hosts: [], includes: {}};
    let cycle = {name: "Again", args: {}, template: [{Again: null}]};
    let hidden = {name: "NoHost", args: {}, template: [{Include: {name: "missing"}}]};
    let missing = {
        name: "Empty",
        args: {},
        template: [{Text: {id: "t", children: ["{missing}"]}}],
    };
    let shape = {
        name: "Twice",
        args: {},
        template: [{Column: {id: "same", children: [{Text: {id: "same", children: ["word"]}}]}}],
    };
    jsx_project([cycle], "Again", {}, target).code == "UI005"
        && jsx_project([hidden], "NoHost", {}, target).code == "UI401"
        && jsx_project([missing], "Empty", {}, target).code == "UI004"
        && jsx_project([shape], "Twice", {}, target).code == "UI001"
        && author_books(
            true,
            map(range(257), |i| {slug: str(i), title: "T", href: "b.html"}),
        ).code
            == "UI005"
}

examples author_stop {
    case() => true;
}

/// Forwarded children see the caller's row. Siblings and the wrapper's attributes see local
/// arguments. Reordering the rows must preserve the identity of the complete subtree.
fn author_frames() -> Bool {
    let source = "component:entaxis-ui-author-tests/";
    let defs = map(["Catalog", "Panel", "Cell"], |k| decl(source + k));
    let target = {layouts: [], hosts: [], includes: {}};
    let rows = [
        {slug: "a", title: "<a>{title}", href: "a.html"},
        {slug: "b", title: "B", href: "b.html"},
    ];
    let a = jsx_project(defs, "Catalog", {rows: rows}, target);
    let b = jsx_project(defs, "Catalog", {rows: reverse(rows)}, target);
    let item = a.root.children[0].children[0];
    a.code == "" && b.code == "" && a.root.children == reverse(b.root.children)
        && pluck(item.children, "id") == ["_k1_a_nheader", "_k1_a_nbody", "_k1_a_nfooter"]
        && item.children[0].text == "Local"
        && item.children[1].label == "Local"
        && pluck(item.children[1].children, "id") == [
            "_k1_a_nbefore",
            "_k1_a_ncell",
            "_k1_a_nhint",
            "_k1_a_nafter",
        ]
        && item.children[1].children[0].text == "Local"
        && item.children[1].children[1].children[0].text == rows[0].title
        && item.children[1].children[1].children[0].id == "_k1_a_ntitle"
        && item.children[1].children[2].text == rows[0].slug
        && item.children[1].children[3].text == "Local"
        && item.children[2].text == "End"
}

examples author_frames {
    case() => true;
}

/// A guard must not resolve the caller's unbound field on a denied branch. Both branches remain
/// subject to static checks. Data and repeated declarations cannot supply markup.
fn guarded_frames() -> Bool {
    let source = "component:entaxis-ui-author-tests/";
    let frame = decl(source + "Gate");
    let page = decl(source + "GatedPage");
    let target = {layouts: [], hosts: [], includes: {}};
    let denied = jsx_project([frame, page], "GatedPage", {allowed: false, value: null}, target);
    let shown = jsx_project([frame, page], "GatedPage", {allowed: true, value: "Hello"}, target);
    let invalid = jsx_project([frame, page], "GatedPage", {allowed: true, value: null}, target);
    let injection = jsx_project([frame], "Gate", {allowed: true, children: []}, target);
    denied.code == "" && denied.root.text == "Denied" && shown.code == ""
        && shown.root.children[0].children[0].text == "Hello"
        && invalid.code == "UI004"
        && !has(invalid, "root")
        && injection.code == "UI004"
        && !has(injection, "root")
}

examples guarded_frames {
    case() => true;
}

/// A body cannot be inserted twice, captured in a loop, or read as a scalar in a layout.
fn bad_frames() -> Bool {
    let target = {layouts: [], hosts: [], includes: {}};
    let slot = {Column: {id: "inside", children: ["{children}"]}};
    let label = {Text: {id: "hint", children: ["{children}"]}};
    let loop = {
        each: "data",
        as: "item",
        children: [{Row: {id: "row", key: "{item}", children: [slot]}}],
    };
    let shapes = [
        [slot, slot],
        ["{children}", "{children}"],
        [slot, label],
        [loop],
        [slot, {if: "show", then: [slot]}],
        [slot, {if: "children", then: [{Row: {id: "label"}}]}],
        [slot, {if: "children.value", then: []}],
        [slot, {each: "children", as: "row", children: [{Row: {id: "row", key: "{row.id}"}}]}],
        [slot, {Text: {id: "hint", children: ["{\tchildren\t}"]}}],
    ];
    all(
        shapes,
        |kids| {
            let c = {
                name: "Example",
                args: {children: "html"},
                template: [{Grid: {id: "root", children: kids}}],
            };
            jsx_check_component(c, {}, target) == "UI001"
        },
    )
}

examples bad_frames {
    case() => true;
}

/// The same bounds apply to wrappers and standalone declarations.
fn frame_limits() -> Bool {
    let target = {layouts: [], hosts: [], includes: {}};
    let slot = {Row: {id: "slot", children: ["{children}"]}};
    let at = fold(range(31), slot, |node, i| {Column: {id: "level" + str(i), children: [node]}});
    let frame = {name: "Frame", args: {children: "html"}, template: [at]};
    let beyond = put(frame, "template", [{Grid: {id: "extra", children: [at]}}]);
    let row = map(range(511), |i| {Text: {id: "n" + str(i), children: ["{{children}}"]}});
    let wide = {Column: {id: "wide", children: row + [slot]}};
    let over = {Column: {id: "over", children: row + [slot, {Row: {id: "extra"}}]}};
    jsx_check_component(frame, {}, target) == ""
        && jsx_check_component(beyond, {}, target) == "UI005"
        && jsx_check_component(put(frame, "template", [wide]), {}, target) == ""
        && jsx_check_component(put(frame, "template", [over]), {}, target) == "UI005"
}

examples frame_limits {
    case() => true;
}

/// Repeated instances of the same layout carry their caller's key.
component Catalog(rows: List<Entry>) {
    <Column id="root">
      <Each of={rows} as="row">
        <Column id="record" key={row.slug}>
          <Panel title="Local">
            <Cell>
              <Text id="title">{row.title}</Text>
            </Cell>
            <Text id="hint">{row.slug}</Text>
          </Panel>
        </Column>
      </Each>
    </Column>
}

/// Static siblings flank a single insertion point.
component Panel(title: String, children: html) {
    <Column id="panel">
      <Text id="header">{title}</Text>
      <Grid id="body" label={title}>
        <Text id="before">{title}</Text>
        {children}
        <Text id="after">{title}</Text>
      </Grid>
      <Text id="footer">End</Text>
    </Column>
}

/// A second layout is itself a child of the first.
component Cell(children: html) {
    <Row id="cell">{children}</Row>
}

/// A denied branch does not evaluate the forwarded body.
component Gate(allowed: Bool, children: html) {
    <If test={allowed}>
      <Column id="scope">
        <Row id="body">{children}</Row>
      </Column>
      <Else>
        <Text id="denied">Denied</Text>
      </Else>
    </If>
}

/// An unselected value can be missing at runtime.
component GatedPage(allowed: Bool, value: String) {
    <Gate allowed={allowed}>
      <Text id="message">{value}</Text>
    </Gate>
}

/// Deliberately use a second component to check argument binding.
component BookTitle(title: String) {
    <Text id="title" role="heading">Read {title}!</Text>
}

/// Both conditional branches have to be checked. Only the selected branch is evaluated.
component Books(title: String, ready: Bool, rows: List<Entry>) {
    <Column id="books" role="main">
      <BookTitle title={title} />
      <If test={ready}>
        <Each of={rows} as="row">
          <Link id="open" key={row.slug} href={row.href}>{row.title}</Link>
        </Each>
        <Else>
          <Text id="empty">Check back later</Text>
        </Else>
      </If>
    </Column>
}
