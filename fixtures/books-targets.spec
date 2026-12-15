/// Compare the portable tree, the static document and an executable projection of one model.
package ui-book-checks;
layer world;
use ui-books, entaxis-ui, entaxis-ui-author, entaxis-ui-compose, entaxis-ui-document,
    entaxis-ui-screen-headless, entaxis-ui-screen-web, entaxis-ui-surface-web, entaxis-ui-kit,
    entaxis-ui-kit-web, entaxis-ui-styles, entaxis-ui-screen-tools;

/// The application has no host declarations or scripts.
fn books_screen() -> entaxis-ui-compose::Screen {
    finite_screen(library_view(), "ui-books/Library")
}

/// Compile only public examples. Never publish the raw graph.
fn books_preview(graph: json) -> Map<String, String> {
    let model = screen_playback(books_screen(), graph);
    let html = screen_html("Books", model);
    if html == "" {
        {}
    } else {
        {
            "index.html": html,
            "theme.css": kit_css(kit_theme()).css + document_layout(),
            "simulation.js": simulation_module(),
        }
    }
}

/// An attempt before opening is refused. Leaving via Cancel must not change the stored value.
fn books_visits(model: entaxis-ui-compose::Playback) -> List<entaxis-ui-screen-headless::Visit> {
    headless_visits(
        model,
        [
            {id: "form"},
            {id: "editNorth"},
            {id: "status", value: "loaned"},
            {id: "discard"},
            {id: "editNorth"},
            {id: "status", value: "loaned"},
            {id: "form"},
            {id: "editSouth"},
            {id: "status", value: "available"},
            {id: "editor"},
        ],
    )
}

/// Both projections have one root. Every term points to the original instance and its definition.
fn same_books() -> Bool {
    let source = library_view();
    let screen = finite_screen(source, "ui-books/Library");
    let nodes = page_walk(source.page.root).nodes;
    let static = DocumentNode(source.page.root);
    screen.code == "" && screen.tree == source.page.root && document_supported(screen.tree)
        && DocumentNode(screen.tree) == static
        && len(screen.sites) == len(nodes)
        && all(
            range(len(nodes)),
            |i| {
                let item = screen.sites[i];
                let node = nodes[i];
                last(item.path) == node.id && startswith(item.definition, "entaxis-ui-kit/")
                    && item.control == default(node.control, node.kind)
                    && item.control == screen.program.terms[item.term].symbol
                    && contains(static, "id=\"" + node.id + "\"")
            },
        )
}

/// A capability failure has no usable tree, transition or partial component index.
fn denied_screen(r: entaxis-ui-compose::Screen, why: String) -> Bool {
    r.code == why && !has(r, "tree") && !has(r, "program") && r.sites == []
}

/// A missing operation and an unknown control are distinct from an absent binding.
fn refused_books() -> Bool {
    let source = library_view();
    let missing = {props: {intent: {does: "archive"}}};
    let bad = put(source, "nodes", put(source.nodes, "editNorth", missing));
    let target = {profile: {controls: ["Column", "Text"], bindings: {}}, operations: []};
    let hidden = {
        name: "Conditional",
        args: {show: "Bool"},
        template: [
            {
                if: "show",
                then: [{Column: {control: "Unknown", id: "bad"}}],
                else: [{Text: {id: "ok", children: ["Visible"]}}],
            },
        ],
    };
    let result = jsx_project(
        [hidden],
        "Conditional",
        {show: false},
        {layouts: [], hosts: [], includes: {}},
    );
    let unbound = put(source.nodes, "editor", {props: {intent: {does: "cancel"}}});
    denied_screen(ui_screen(source, target), "unknown-capability")
        && denied_screen(
            finite_screen(put(source, "nodes", unbound), "ui-books/Library"),
            "incomplete-controls",
        )
        && denied_screen(finite_screen(bad, "ui-books/Library"), "unsupported-action")
        && result.code == "UI401"
        && !has(result, "root")
}

/// Nested choices have names independent of array position and keep the original literal operand.
fn nested_choices() -> Bool {
    let source = library_view();
    let choice = {kind: "Choice", props: {binds: "draft.status"}, children: []};
    let item = {name: "availability", choice: choice};
    let fields = [{field: "id", visible: false}, item];
    let props = {columns: [item], rowActions: [item], metadata: {choice: choice}};
    let bindings = {form: {props: {fields: fields}}, catalog: {props: props}};
    let view = put(source, "nodes", bindings);
    let controls = set(pluck(books_screen().sites, "control"));
    let target = {profile: {controls: controls, bindings: {}}, operations: []};
    let checked = ui_screen(view, target);
    let sites = filter(checked.sites, |s| last(s.path) == "choice");
    let form = find(checked.sites, |s| s.control == "Form");
    let term = checked.program.terms[form.term];
    let literal = checked.program.terms[term.args[index_of(term.keys, "fields")]];
    let twice = put(view, "nodes", {catalog: {props: {columns: [item, item]}}});
    let row = [{name: "remove", does: "Remove"}];
    let handlers = [
        {form: {props: {does: "Remove"}}},
        {catalog: {props: {rowActions: row}}},
        {catalog: {inputs: {rowActions: ui_const(row)}}},
    ];
    checked.code == "" && literal.op == "literal" && literal.value == fields
        && len(screen_tuning(checked)) == len(checked.sites)
        && all(
            handlers,
            |h| denied_screen(ui_screen(put(source, "nodes", h), target), "unsupported-action"),
        )
        && count(checked.program.terms, |t| t.op == "literal" && t.value == fields) == 1
        && pluck(sites, "path") == [
            ["Books", "books", "catalog", "columns", "availability", "choice"],
            ["Books", "books", "catalog", "rowActions", "availability", "choice"],
            ["Books", "books", "editor", "form", "fields", "availability", "choice"],
        ]
        && denied_screen(ui_screen(twice, target), "duplicate-site")
}

/// Changing presentation never changes activation. Styling ordinary text cannot create a button.
fn semantic_books() -> Bool {
    let screen = books_screen();
    let form = screen.tree.children[2].children[0];
    let save = last(last(form.children).children);
    let plain = {kind: "Text", id: "plain", text: "Plain", style: "kit-submit"};
    let tab = {
        kind: "Column",
        control: "Tab",
        role: "group",
        label: "Preview",
        id: "panel",
        children: [plain],
    };
    let tabs = {
        kind: "Column",
        control: "Tabs",
        role: "group",
        label: "Views",
        id: "switch",
        children: [tab],
    };
    document_supported(put(form, "style", "changed"))
        && contains(DocumentNode(put(form, "style", "changed")), "<form ")
        && contains(DocumentNode(put(save, "style", "changed")), "type=\"submit\"")
        && contains(DocumentNode(tabs), "type=\"radio\"")
        && !document_supported(tab)
        && !contains(DocumentNode(plain), "<button")
}

/// Private Studio metadata stays separate from the public, data-minimal Web artifact.
fn books_review(graph: json) -> json {
    let model = screen_playback(books_screen(), graph);
    let screen = model.screen;
    let paths = headless_paths(model);
    if model.code != "" {
        {}
    } else {
        {
            definitions: screen_definitions(screen),
            components: map(screen.sites, |s| site_coverage(s, model)),
            tuning: screen_tuning(screen),
            observed: headless_screen(model),
            first: model.first,
            paths: paths,
            keyboard: keyboard_paths(model, paths),
            steps: books_visits(model),
        }
    }
}
