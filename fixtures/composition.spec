/// One JSX library, a live collection, a named action and a deferred book editor. This exercises
/// the same checked component graph consumed by form composition.
package ui-composition-checks;
use entaxis-ui-compose, entaxis-ui-forms, entaxis-ui-kit, entaxis-ui-jsx, entaxis-ui-author,
    entaxis-ui-surface;

/// Synthetic data and controls for a library.
domain books;

/// The actual supported host capabilities. No program is evaluated to bind a view.
fn book_profile() -> entaxis-ui-surface::Profile {
    {
        controls: [
            "Scope",
            "PageRegistry",
            "Overlays",
            "Stack",
            "Page",
            "Header",
            "Group",
            "ActionControl",
            "Section",
            "Collection",
            "Overlay",
            "Form",
        ],
        bindings: {urlState: [2], scope: [0], activation: [1], read: [3], liveRows: [2]},
    }
}

/// Project only the entry's own catalog, so unrelated hosts cannot leak in.
fn book_part(name: String, data: entaxis-ui-author::JsxScope,
    target: entaxis-ui-author::JsxTarget) -> entaxis-ui-author::JsxResult {
    jsx_project(jsx_catalog(jsx_components("ui-composition-checks"), name), name, data, target)
}

/// The book pages share one list of allowed host controls.
fn book_target() -> entaxis-ui-author::JsxTarget {
    {layouts: [], hosts: ["ActionControl", "Collection", "BookEditor"], includes: {}}
}

/// Bind ordinary pages without prebuilt content.
fn book_page(name: String) -> entaxis-ui-author::JsxResult {
    book_part(name, {}, book_target())
}

/// Inclusion and forwarding must link the same nested nodes to the same declarations.
fn book_sources() -> Bool {
    let editor = book_page("EditBook");
    let target = put(book_target(), "checked_includes", {editor: editor});
    let included = book_part("Included", {}, target);
    let forwarded = book_page("Forwarded");
    let raw = put(book_target(), "includes", {editor: editor.root});
    let legacy = book_part("Included", {}, raw);
    let ambiguous = book_part("Included", {}, merge(target, raw));
    included.code == "" && included.root == forwarded.root
        && included.definitions == forwarded.definitions
        && included.definitions.page == "ui-composition-checks/BooksFrame"
        && included.definitions.editor == "ui-composition-checks/EditBook"
        && included.definitions.form == "ui-composition-checks/EditBook"
        && legacy.root == included.root
        && !has(legacy.definitions, "editor")
        && ambiguous.code == "UI401"
        && !has(ambiguous, "root")
}

/// A repeated owner resolves once, whether it belongs to a package root or a named part.
fn book_locations() -> Bool {
    let owner = "ui-composition-checks/EditBook";
    let card = "entaxis-ui-kit/Card";
    let index = jsx_sources(
        [owner, card, owner, "EditBook", "missing/Books", "entaxis-ui-kit/Unknown"],
    );
    let editor = find(index, |s| s.name == owner);
    let layout = find(index, |s| s.name == card);
    len(index) == 2 && editor != null && layout != null && editor.part == 0
        && editor.file == spec_source("ui-composition-checks").file
        && layout.part > 0
        && layout.file == spec_source("entaxis-ui-kit").parts[layout.part - 1].file
        && layout.file == decl("component:" + card).file
        && all(index, |s| s.span.line > 0 && s.span.column == 1 && s.span.end > s.span.start)
}

/// An included result cannot attach an owner to a sibling or lose a descendant's source.
fn refuses_bad_sources() -> Bool {
    let editor = book_page("EditBook");
    let owners = editor.definitions;
    let invalid = [
        book_page("Unknown"),
        put(editor, "code", "UI001"),
        put(editor, "path", ""),
        put(editor, "root", null),
        put(editor, "definitions", null),
        put(editor, "definitions", {editor: owners.editor}),
        put(editor, "definitions", put(owners, "page", owners.editor)),
        put(editor, "definitions", put(owners, "form", "ui-composition-checks/Missing")),
    ];
    all(
        invalid,
        |part| {
            let target = put(book_target(), "checked_includes", {editor: part});
            let result = book_part("Included", {}, target);
            result.code == "UI001" && result.path == "Included/0/0/0/0/0" && !has(result, "root")
                && !has(result, "definitions")
        },
    )
}

/// Keyed imports survive reordering, with no renaming or collisions with the parent.
fn book_labels() -> Bool {
    let a = book_part("BookLabel", {id: "a"}, book_target());
    let b = book_part("BookLabel", {id: "b"}, book_target());
    let target = put(book_target(), "checked_includes", {a: a, b: b, wrong: b});
    let ab = book_part("Labels", {ids: ["a", "b"]}, target);
    let ba = book_part("Labels", {ids: ["b", "a"]}, target);
    let list = book_part("BookLabel", {id: "list"}, book_target());
    let collision = put(book_target(), "checked_includes", {list: list});
    ab.code == "" && ba.code == "" && ab.definitions == ba.definitions
        && ab.definitions.a == "ui-composition-checks/BookLabel"
        && ab.definitions.b == ab.definitions.a
        && pluck(ba.root.children, "id") == ["b", "a"]
        && book_part("Labels", {ids: ["a", "a"]}, target).code == "UI012"
        && book_part("Labels", {ids: ["wrong"]}, target).code == "UI012"
        && book_part("Labels", {ids: ["list"]}, collision).code == "UI001"
}

/// A prebuilt group inside a keyed shelf has the same instance paths as its component call.
fn shelf_editors() -> Bool {
    let rows = ["a_b", "b"];
    let editors = book_part("BookEditors", {ids: rows}, book_target());
    let target = put(book_target(), "checked_includes", {editors: editors});
    let args = {ids: ["a", "a_b"], rows: rows, included: true};
    let direct = book_part("Shelves", put(args, "included", false), book_target());
    let included = book_part("Shelves", args, target);
    let reversed = book_part("Shelves", put(args, "ids", reverse(args.ids)), target);
    let profile = {controls: ["Column", "Row", "BookEditor"], bindings: {}};
    let screen = ui_screen({name: "Shelves", page: included}, {profile: profile, operations: []});
    let sources = jsx_sources(pluck(screen.sites, "definition"));
    let form = find(screen.sites, |s| s.key == "_k1_a_k3_a_b_nform");
    direct.code == "" && included.code == "" && reversed.code == ""
        && included.root == direct.root
        && included.definitions == direct.definitions
        && reversed.definitions == direct.definitions
        && reversed.root.children == reverse(direct.root.children)
        && included.definitions["_k1_a_neditors"] == "ui-composition-checks/BookEditors"
        && included.definitions["_k3_a_b_k1_b_nrow"] == "ui-composition-checks/BookEditors"
        && screen.code == ""
        && form != null
        && form.control == "BookEditor"
        && form.parent == "_k1_a_k3_a_b_neditor"
        && form.definition == "ui-composition-checks/EditBook"
        && len(sources) == 3
        && any(sources, |s| s.name == form.definition && s.span.line > 0)
}

/// Reusing a projection grants no new host capabilities and consumes the normal expansion bound.
fn shelf_refusals() -> Bool {
    let rows = map(range(24), |i| str(i));
    let group = book_part("BookEditors", {ids: rows}, book_target());
    let args = {ids: ["a"], rows: rows, included: true};
    let target = put(book_target(), "checked_includes", {editors: group});
    let raw = put(book_target(), "includes", {editors: group.root});
    let restricted = {
        layouts: [],
        hosts: ["BookEditor"],
        includes: {},
        checked_includes: {editors: book_page("Books")},
    };
    let denied = book_part("Shelves", args, restricted);
    let large = book_part("Shelves", put(args, "ids", map(range(16), |i| str(i))), target);
    book_part("Shelves", args, raw).code == "UI012" && denied.code == "UI001"
        && !has(denied, "root")
        && !has(denied, "definitions")
        && large.code == "UI005"
        && !has(large, "root")
        && !has(large, "definitions")
}

/// Give each activated list one scoped read.
fn book_list() -> entaxis-ui-compose::BoundView {
    let source = {view: "library.Books", paging: "server", params: {page: "state.page"}};
    let live = {channel: "books", effect: "patch_row", on: ["BookChanged"]};
    {
        name: "Books",
        page: book_page("Books"),
        locals: [
            {
                names: ["search", "setSearch"],
                source: ui_call("urlState", [ui_const("search"), ui_const("")]),
            },
            {names: ["scope"], source: ui_call("scope", [])},
            {names: ["active", "activate"], source: ui_call("activation", [ui_const("eager")])},
            {
                names: ["read"],
                source: ui_call(
                    "read",
                    [ui_const(source), ui_field(ui_ref("scope"), "values"), ui_ref("active")],
                ),
            },
            {names: ["data"], source: ui_call("liveRows", [ui_ref("read"), ui_const(live)])},
        ],
        nodes: {
            scope: {
                control: "Scope",
                inputs: {
                    values: ui_record({state: ui_record({search: ui_ref("search")})}),
                    setters: ui_record({"state.search": ui_ref("setSearch")}),
                },
            },
            registry: {control: "PageRegistry"},
            page: {control: "Page"},
            content: {control: "Stack"},
            dialogs: {
                control: "Overlays",
                inputs: {overlays: ui_record({edit: ui_defer("EditBook")})},
            },
            top: {control: "Header", props: {title: "Books"}},
            actions: {control: "Group", into: "actions"},
            edit: {props: {action: {name: "edit", opens: "edit", label: "Edit"}}},
            list: {
                control: "Section",
                props: {name: "list"},
                inputs: {
                    active: ui_ref("active"),
                    onActivate: ui_ref("activate"),
                    data: ui_ref("data"),
                },
            },
            items: {
                props: {columns: [{name: "title", label: "Title"}], rowActions: [{opens: "edit"}]},
            },
        },
    }
}

/// One policy is reused in the editor and in the independent form composition check.
fn title_policy() -> entaxis-ui-surface::InputPolicy {
    jsx_fields(
        "ui-composition-checks",
        "BookFields",
        {Title: {max: 64, required: true, message: "Enter the title."}},
    )
}

/// Route identity is a hidden operand of an edit.
fn book_editor() -> entaxis-ui-compose::BoundView {
    let path = "pages/books/overlays/edit";
    let key = {
        field: "id",
        name: "id",
        binds: "params.id",
        visible: false,
        "data-ui-path": path + "/fields/id",
    };
    {
        name: "EditBook",
        page: book_page("EditBook"),
        nodes: {
            editor: {control: "Overlay", props: {kind: "drawer", "data-ui-path": path}},
            form: {
                control: "Form",
                props: {
                    does: "update",
                    loads: {view: "library.Book", params: {id: "params.id"}},
                    fields: [key] + form_controls(path, title_policy()),
                },
            },
        },
    }
}

/// No imported expression graph or second layout is needed.
fn book_projection(list: entaxis-ui-compose::BoundView) -> entaxis-ui-compose::Projection {
    jsx_surface(
        {area: "pages", id: "books", name: "Library", main: "Books", views: []},
        [list, book_editor()],
        book_profile(),
    )
}

/// Compare stable identities and resolve edges independently of expression numbering.
fn book_structure(p: entaxis-ui-compose::Projection) -> Bool {
    let v = p.unit.views[0];
    let ids = p.sites.Books;
    let page = v.terms[ids.page];
    let top = v.terms[ids.top];
    let actions = v.terms[ids.actions];
    let list = v.terms[ids.list];
    let overlays = v.terms[ids.dialogs];
    let dialogs = v.terms[overlays.args[index_of(overlays.keys, "overlays")]];
    let deferred = v.terms[dialogs.args[0]];
    let values = v.terms[list.args[index_of(list.keys, "data")]];
    v.root == ids.scope && page.args == [ids.top, ids.content]
        && v.terms[ids.content].args == [ids.list]
        && top.args[index_of(top.keys, "actions")] == ids.actions
        && actions.args == [ids.edit]
        && last(list.args) == ids.items
        && values.op == "reference"
        && values.symbol == "data"
        && v.terms[last(v.bindings).source].symbol == "liveRows"
        && deferred.op == "slot"
        && v.terms[deferred.args[0]].symbol == "EditBook"
}

/// Book details may carry a code or a nested category. Only the owner knows these paths.
fn guarded_editor() -> entaxis-ui-compose::Projection {
    let source = book_editor();
    let category = ui_field(ui_ref("book"), "category");
    let inputs = {
        title: ui_text_or(ui_field(ui_ref("book"), "name"), "Edit book"),
        selected: ui_apply(
            "fallback",
            "",
            [],
            [ui_nonempty_text(ui_field(category, "code")), ui_nonempty_text(category)],
        ),
    };
    let editor = put(source.nodes.editor, "inputs", inputs);
    let view = merge(
        source,
        {
            nodes: put(source.nodes, "editor", editor),
            locals: [{names: ["book"], source: ui_call("scope", [])}],
        },
    );
    jsx_surface(
        {area: "pages", id: "books", name: "Library", main: "EditBook", views: []},
        [view],
        book_profile(),
    )
}

/// The real form composer requires a unique literal operand and preserved hidden identity.
fn book_form(p: entaxis-ui-compose::Projection) -> Bool {
    let store = {
        rows: "books",
        detail: "book",
        key: "id",
        parameter: "id",
        parent: "",
        create: "",
        edit: "update",
        remove: "",
    };
    let result = compose_bindings([p.unit], {update: title_policy()}, [store], []);
    result.code == "" && surface_valid(result.units[0], book_profile())
        && result.units[0].views[1].terms[p.sites.EditBook.form].symbol == "Form"
}

/// A mismatched layout cannot leave a partial view in a publishable result.
fn book_refuses(nodes: Map<String, entaxis-ui-compose::NodeBinding>, code: String) -> Bool {
    let source = book_list();
    let result = book_projection(put(source, "nodes", merge(source.nodes, nodes)));
    result.code == code && !has(result, "unit") && result.sites == {}
}

/// A read, named action, deferred editor and the common refusal cases.
#[domain(books)]
system Library {
    scenario page {
        expect {
            book_projection(book_list()).code == "";
            book_structure(book_projection(book_list()));
            book_form(book_projection(book_list()));
        }
    }

    /// A shared frame preserves every binding, including the deferred editor and named actions.
    scenario nested-frame {
        expect {
            book_page("FramedBooks").code == "";
            book_page("FramedBooks").root == book_page("Books").root;
            book_projection(put(book_list(), "page", book_page("FramedBooks")))
                == book_projection(book_list());
        }
    }

    scenario included-sources {
        expect {
            book_sources();
            book_locations();
            refuses_bad_sources();
            book_labels();
        }
    }

    scenario reused-editors {
        expect {
            shelf_editors();
            shelf_refusals();
        }
    }

    scenario guarded-text {
        expect {
            guarded_editor().code == "";
            surface_valid(guarded_editor().unit, book_profile());
            book_refuses(
                {
                    list: {
                        control: "Section",
                        inputs: {label: ui_apply("nonempty_text", "", [], [])},
                    },
                },
                "invalid-surface",
            );
        }
    }

    scenario invalid {
        expect {
            book_refuses({scope: {control: "Scope", into: "nowhere"}}, "invalid-tree");
            book_refuses({items: {props: {role: "second"}}}, "invalid-property");
            book_refuses({actions: {into: "__proto__"}}, "invalid-property");
            book_refuses({gone: {control: "Header"}}, "unknown-node");
            book_refuses({actions: {control: "Group", into: "title"}}, "invalid-property");
            book_refuses({items: {control: "Missing"}}, "invalid-surface");
            book_refuses(
                {list: {control: "Section", inputs: {data: ui_ref("missing")}}},
                "invalid-surface",
            );
            book_refuses(
                {list: {control: "Section", inputs: {data: ui_call("read", [])}}},
                "invalid-surface",
            );
            book_refuses(
                {page: {control: "Page", inputs: {dialog: ui_defer("Books")}}},
                "invalid-surface",
            );
        }
    }
}

/// The component declaration is the only source of child order and nesting.
component Books() {
    <Column id="scope">
      <Column id="registry">
        <Column id="dialogs">
          <Column id="page">
            <Row id="top">
              <Column id="actions">
                <Host id="edit" name="ActionControl" role="action" />
              </Column>
            </Row>
            <Column id="content">
              <Column id="list">
                <Host id="items" name="Collection" role="collection" />
              </Column>
            </Column>
          </Column>
        </Column>
      </Column>
    </Column>
}

/// Reusable page structure, independent of the controls selected by the caller.
component BooksFrame(children: html) {
    <Column id="scope">
      <Column id="registry">
        <Column id="dialogs">
          <Column id="page">{children}</Column>
        </Column>
      </Column>
    </Column>
}

/// The page supplies the header and collection together in their original order.
component FramedBooks() {
    <BooksFrame>
      <Row id="top">
        <Column id="actions">
          <Host id="edit" name="ActionControl" role="action" />
        </Column>
      </Row>
      <Column id="content">
        <Column id="list">
          <Host id="items" name="Collection" role="collection" />
        </Column>
      </Column>
    </BooksFrame>
}

/// The same element name can be used as a host and inside the kit.
component EditBook() {
    <Column id="editor">
      <Host id="form" name="BookEditor" />
    </Column>
}

/// Mount the checked editor in a reusable page.
component Included() {
    <BooksFrame>
      <Include name="editor" />
    </BooksFrame>
}

/// The editor can also be projected directly as the page body.
component Forwarded() {
    <BooksFrame>
      <EditBook />
    </BooksFrame>
}

/// A prebuilt label has the same stable identity as its row.
component BookLabel(id: String) {
    <Text id={id}>{id}</Text>
}

/// Refer to a checked label by key, independent of the current list order.
component Labels(ids: List<String>) {
    <Column id="list">
      <Each of={ids} as="key">
        <Include name={key} key={key} />
      </Each>
    </Column>
}

/// Keep the key of each editor when this group is reused in another list.
component BookEditors(ids: List<String>) {
    <Column id="editors">
      <Each of={ids} as="id">
        <Row id="row" key={id}>
          <EditBook />
        </Row>
      </Each>
    </Column>
}

/// A shelf can host a prebuilt group or call the original component.
component Shelves(ids: List<String>, rows: List<String>, included: Bool) {
    <Column id="library">
      <Each of={ids} as="shelf">
        <Column id="shelf" key={shelf}>
          <If test={included}>
            <Include name="editors" />
            <Else>
              <BookEditors ids={rows} />
            </Else>
          </If>
        </Column>
      </Each>
    </Column>
}

/// The owner supplies the field vocabulary and validation examples.
component BookFields() {
    <Form id="book" label="Book">
      <Host id="title" name="Title" role="field" label="Title" />
    </Form>
}
