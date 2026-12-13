/// Compare static and computed action records from the same JSX page.
package ui-action-checks;
use entaxis-ui-author, entaxis-ui-compose, entaxis-ui-edits, entaxis-ui-surface;

/// Publication and discovery must use the same commands.
domain actions;

/// Project the declarations. A command in metadata must not become an action.
fn action_page(rows: entaxis-ui-compose::Operand,
    actions: entaxis-ui-compose::Operand) -> entaxis-ui-surface::Surface {
    let hosts = ["Collection", "Record", "ActionControl"];
    let page = jsx_project(
        [decl("component:ui-action-checks/Catalog")],
        "Catalog",
        {},
        {layouts: [], hosts: hosts, includes: {}},
    );
    let view = {
        name: "Catalog",
        page: page,
        nodes: {
            books: {
                props: {"data-ui-path": "pages/books/list", metadata: {does: "library.Decoy"}},
                inputs: {rowActions: rows},
            },
            book: {props: {"data-ui-path": "pages/books/detail"}, inputs: {actions: actions}},
            single: {
                props: {action: {does: "library.Order", "data-ui-path": "pages/books/order"}},
            },
        },
    };
    jsx_surface(
        {area: "pages", id: "books", name: "Catalog", main: "Catalog", views: []},
        [view],
        {controls: hosts + ["Column"], bindings: {availableActions: [0]}},
    ).unit
}

/// A report with the wrong number of sites or an invented command fails the comparison.
fn action_paths(page: entaxis-ui-surface::Surface) -> Map<String, String> {
    let ops = ["library.Remove", "library.Provision", "library.Order", "library.Decoy"];
    let report = edit_inventory([page], ops, {});
    let sites = pluck(report.contracts, "site");
    if report.missing == ["library.Decoy"] && len(sites) == 3
        && all(sites, |s| !s.form && !s.unresolved && s.fields == [])
        && report.profiles == []
        && report.requirements == [] {
        from_entries(map(sites, |s| [s.command, s.path]))
    } else {
        {}
    }
}

/// Reuse the public projection, including the importer's structural list representation.
#[domain(actions)]
system Inventory {
    let path = "pages/books/list/row_actions/remove";
    let upload = "pages/books/detail/actions/import";
    let remove = {name: "remove", does: "library.Remove", "data-ui-path": let.path};
    let provision = {"data-ui-path": let.upload, upload: {does: "library.Provision"}};
    let second = "pages/books/list/row_actions/second";
    let shared = ui_const(
        [{name: "a", does: "library.Remove"}, {name: "b", does: "library.Remove"}],
    );
    let repeated = filter(
        discover([action_page(let.shared, ui_const([]))]),
        |s| s.command == "library.Remove",
    );
    let spread = ui_apply("record", "", [""], [ui_const(let.remove)]);
    let wrapped = ui_apply("record", "", [""], [ui_const(let.provision)]);
    let merged = ui_apply(
        "record",
        "",
        ["", "does"],
        [ui_const(put(let.remove, "does", "library.Decoy")), ui_const("library.Remove")],
    );
    let row = ui_record({does: ui_const("library.Remove"), "data-ui-path": ui_const(let.path)});
    let structured = ui_record({does: ui_const("library.Provision")});
    let action = ui_record({"data-ui-path": ui_const(let.upload), upload: let.structured});
    let mixed = ui_record(
        {"data-ui-path": ui_const(let.upload), upload: ui_const(let.provision.upload)},
    );
    let expected = {
        "library.Remove": let.path,
        "library.Provision": let.upload,
        "library.Order": "pages/books/order",
    };
    let static_rows = ui_const([let.remove, {opens: "edit"}]);
    let static_actions = ui_const([let.provision]);
    let both = ui_const([let.remove, put(let.remove, "data-ui-path", let.second)]);
    let decoys = ui_const(
        [
            {opens: "edit", bind: {does: "library.Decoy"}},
            {does: false},
            {does: " "},
            {upload: null},
            {upload: {does: 2}},
            null,
        ],
    );
    let inherited = action_page(
        ui_const([{name: "remove", does: "library.Remove"}]),
        ui_const([{upload: {does: "library.Provision"}}]),
    );

    scenario static-actions {
        expect {
            action_paths(action_page(let.static_rows, let.static_actions)) == let.expected;
        }
    }

    scenario structured-actions {
        expect {
            action_paths(
                action_page(
                    ui_apply("list", "", [], [let.row]),
                    ui_apply("list", "", [], [let.action]),
                ),
            )
                == let.expected;
        }
    }

    scenario mixed-actions {
        expect {
            action_paths(
                action_page(
                    ui_apply("list", "", [], [ui_const(let.remove)]),
                    ui_apply("list", "", [], [let.mixed]),
                ),
            )
                == let.expected;
        }
    }

    scenario repeated-command {
        expect {
            pluck(
                filter(
                    discover([action_page(let.both, ui_const([]))]),
                    |s| s.command == "library.Remove",
                ),
                "path",
            )
                == [let.path, let.second];
        }
    }

    scenario anonymous-siblings {
        expect {
            len(let.repeated) == 2;
            len(set(pluck(let.repeated, "path"))) == 2;
            all(let.repeated, |s| s.unresolved);
        }
    }

    scenario action-spreads {
        expect {
            action_paths(
                action_page(
                    ui_apply("list", "", [], [let.spread]),
                    ui_apply("list", "", [], [let.wrapped]),
                ),
            )
                == let.expected;
            action_paths(action_page(ui_apply("list", "", [], [let.merged]), let.static_actions))
                == let.expected;
            action_paths(
                action_page(
                    ui_apply("list", "", [], [ui_apply("record", "", [""], [let.row])]),
                    let.static_actions,
                ),
            )
                == let.expected;
        }
    }

    scenario unknown-actions {
        expect {
            pluck(discover([action_page(ui_call("availableActions", []), let.decoys)]), "command")
                == ["library.Order"];
            pluck(
                discover([action_page(ui_const(let.remove), ui_const(let.provision))]),
                "command",
            )
                == ["library.Order"];
        }
    }

    scenario inherit-path {
        expect {
            sorted(pluck(discover([let.inherited]), "path"))
                == ["pages/books/detail", "pages/books/list", "pages/books/order"];
        }
    }
}

/// Both list and single-action controls belong to the same page.
component Catalog() {
    <Column id="page">
      <Host id="books" name="Collection" />
      <Host id="book" name="Record" />
      <Host id="single" name="ActionControl" />
    </Column>
}
