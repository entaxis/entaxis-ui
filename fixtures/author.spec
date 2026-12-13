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
