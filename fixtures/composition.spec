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
fn book_page(name: String) -> entaxis-ui-author::JsxResult {
    jsx_project(
        jsx_catalog(jsx_components("ui-composition-checks"), name),
        name,
        {},
        {layouts: [], hosts: ["ActionControl", "Collection", "BookEditor"], includes: {}},
    )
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

/// The owner supplies the field vocabulary and validation examples.
component BookFields() {
    <Form id="book" label="Book">
      <Host id="title" name="Title" role="field" label="Title" />
    </Form>
}
