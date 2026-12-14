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

/// The same command may occur on a button, its confirmation and a row in a tab.
fn editor_page(bulk: entaxis-ui-compose::Operand, nodes: entaxis-ui-compose::Operand,
    actions: entaxis-ui-compose::Operand,
    tabs: entaxis-ui-compose::Operand) -> entaxis-ui-surface::Surface {
    let hosts = ["Collection", "GraphEditorView", "Form", "Overlay", "Confirm", "Toggle"];
    let toggle = {
        kind: "Toggle",
        props: {action: {does: "library.Toggle", "data-ui-path": "pages/books/toggle"}},
        children: [],
    };
    let decoy = {does: "library.Decoy"};
    let view = {
        name: "Editor",
        page: jsx_project(
            [decl("component:ui-action-checks/Editor")],
            "Editor",
            {},
            {layouts: [], hosts: hosts, includes: {}},
        ),
        nodes: {
            list: {
                props: {
                    items: [{name: "toggle", node: toggle}, {metadata: toggle}],
                    nodeActions: [decoy],
                },
                inputs: {bulkActions: bulk},
            },
            graph: {props: {bulkActions: [decoy]}, inputs: {nodeActions: nodes}},
            form: {
                props: {"data-ui-path": "pages/books/edit", does: "library.Save"},
                inputs: {actions: actions, tabs: tabs},
            },
        },
    };
    let page = jsx_surface(
        {area: "pages", id: "books", name: "Editor", main: "Editor", views: []},
        [view],
        {controls: hosts + ["Column"], bindings: {availableActions: [0]}},
    );
    page.unit
}

/// Require every site to resolve to the command registered by its owner.
fn editor_sites(bulk: entaxis-ui-compose::Operand, nodes: entaxis-ui-compose::Operand,
    actions: entaxis-ui-compose::Operand,
    tabs: entaxis-ui-compose::Operand) -> Map<String, String> {
    let page = editor_page(bulk, nodes, actions, tabs);
    let ops = [
        "library.Save",
        "library.Flag",
        "library.Remove",
        "library.Toggle",
        "library.Decoy",
    ];
    let report = edit_inventory([page], ops, {});
    let sites = pluck(report.contracts, "site");
    if report.missing == ["library.Decoy"] && len(sites) == 7
        && all(sites, |s| !s.unresolved && s.form == (s.command == "library.Save")) {
        from_entries(map(sites, |s| [s.path, s.command]))
    } else {
        {}
    }
}

/// Focus on the paths in the tab, omitting the form and the list outside it.
fn nested_sites(tabs: entaxis-ui-compose::Operand) -> List<entaxis-ui-edits::Site> {
    let empty = ui_const([]);
    let page = editor_page(empty, empty, empty, tabs);
    filter(discover([page]), |s| !s.form && s.path != "pages/books/toggle")
}

/// Exercise a complete create and confirmed removal pair. A dynamic spread can replace a required
/// participant after the inventory has seen it.
fn collection_ready(uncertain: String) -> Bool {
    let path = "pages/books/overlays/";
    let list = "pages/books/list";
    let remove = {
        does: "library.Remove",
        "data-ui-path": list + "/row_actions/remove",
        confirmOpens: "remove",
        bind: {id: "row.id"},
    };
    let controls = {
        opener: ui_apply(
            "control",
            "ActionControl",
            ["action"],
            [ui_const({opens: "create", "data-ui-path": "pages/books/add"})],
        ),
        form: ui_apply(
            "control",
            "Form",
            ["does", "fields", "data-ui-path"],
            [
                ui_const("library.Create"),
                ui_const([{name: "title", "data-ui-path": "fields/title"}]),
                ui_const(path + "create"),
            ],
        ),
        dialog: ui_apply(
            "control",
            "Confirm",
            ["data-ui-path", "confirmLabel"],
            [ui_const(path + "remove"), ui_const("Remove")],
        ),
        list: ui_apply(
            "control",
            "Collection",
            ["data-ui-path", "rowActions", "columns", "data"],
            [
                ui_const(list),
                ui_const([remove]),
                ui_const([{field: "title"}]),
                ui_call("read", [ui_const({view: "library.Books"})]),
            ],
        ),
    };
    let inputs = map(
        entries(controls),
        |entry| if entry.key == uncertain {
            ui_apply(
                "record",
                "",
                ["content", ""],
                [entry.value, ui_call("availableActions", [])],
            )
        } else {
            entry.value
        },
    );
    let terms = ui_apply("control", "Column", [], inputs).terms;
    let view = {name: "Books", root: len(terms) - 1, bindings: [], terms: terms};
    let unit = {area: "pages", id: "books", main: "Books", name: "Books", views: [view]};
    collection_pairs([unit], discover([unit]), {}, {"library.Create": "library.Remove"})[0]
        != null
}

/// Keep every form in the inventory. Only a fixed control may supply an executable profile.
fn edit_eligible(dynamic: Bool, automatic: Bool) -> Bool {
    let common = {name: "title", field: "title", "data-ui-path": "fields/title"};
    let field = if automatic { put(common, "as", "toggle") } else { common };
    let form = ui_apply(
        "control",
        "Form",
        ["does", "loads", "fields", "data-ui-path", "save"],
        [
            ui_const("library.Edit"),
            ui_const({view: "library.Book"}),
            ui_const([field]),
            ui_const("form"),
            ui_const(if automatic { "on_change" } else { "explicit" }),
        ],
    );
    let holder = if dynamic {
        ui_apply("record", "", ["content", ""], [form, ui_call("availableActions", [])])
    } else {
        ui_record({content: form})
    };
    let terms = ui_apply("control", "Column", ["item"], [holder]).terms;
    let view = {name: "Catalog", root: len(terms) - 1, bindings: [], terms: terms};
    let app = {area: "pages", id: "books", name: "Catalog", main: "Catalog", views: [view]};
    let policies = {"library.Edit": {partial: !automatic, fields: {title: {max: 10}}}};
    let report = edit_inventory([app], ["library.Edit"], policies);
    let contract = report.contracts[0];
    let fields = if automatic { len(contract.automatic) } else { len(report.profiles[0].fields) };
    contract.site.unresolved == dynamic && fields == (if dynamic { 0 } else { 1 })
}

/// Bind the ordinary controls once. Presentation may rearrange the controls, but it must not add
/// another action to either the page or its confirmation.
fn books_surface() -> entaxis-ui-surface::Surface {
    let hosts = ["FilterBar", "Collection", "Choice", "Overlay", "Confirm"];
    let remove = {
        name: "delete",
        label: "Delete",
        does: "library.Remove",
        "data-ui-path": "pages/books/list/remove",
        confirm: {
            kind: "Overlay",
            props: {"data-ui-path": "pages/books/confirm"},
            children: [{kind: "Confirm", props: {does: "library.Remove"}, children: []}],
        },
    };
    let view = {
        name: "Books",
        page: jsx_project(
            [decl("component:ui-action-checks/Books")],
            "Books",
            {},
            {layouts: [], hosts: hosts, includes: {}},
        ),
        nodes: {
            filters: {
                props: {
                    "data-ui-path": "pages/books/filters",
                    search: {binds: "state.q", label: "Search"},
                    choices: map(
                        ["genre", "author"],
                        |name| {
                            kind: "Choice",
                            props: {binds: "state." + name, label: name},
                            children: [],
                        },
                    ),
                    binds: ["state.q", "state.genre", "state.author"],
                    reset: {label: "Clear"},
                },
            },
            list: {
                props: {
                    "data-ui-path": "pages/books/list",
                    columns: [{name: "title", field: "title", label: "Book", sortable: true}],
                    rowActions: [{name: "edit", opens: "edit", label: "Edit"}, remove],
                },
            },
        },
    };
    jsx_surface(
        {area: "pages", id: "books", name: "Books", main: "Books", views: []},
        [view],
        {controls: hosts + ["Column"], bindings: {}},
    ).unit
}

/// Read both the action and the confirmation without dropping duplicate commands.
fn books_sites() -> List<String> {
    let report = edit_inventory([books_surface()], ["library.Remove"], {});
    let sites = pluck(report.contracts, "site");
    if report.missing == [] && all(
        sites,
        |s| !s.unresolved && !s.form && s.command == "library.Remove",
    ) {
        sorted(pluck(sites, "path"))
    } else {
        []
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
    let flag = {does: "library.Flag", "data-ui-path": "pages/books/bulk/flag"};
    let node = put(let.flag, "data-ui-path", "pages/books/node/flag");
    let decoy = {does: "library.Decoy"};
    let dialog = {
        kind: "Overlay",
        props: {"data-ui-path": "pages/books/confirm", metadata: let.decoy},
        children: [
            {kind: "Confirm", props: {does: "library.Remove"}, children: []},
            {kind: "Text", props: let.decoy, children: []},
        ],
    };
    let removal = {
        does: "library.Remove",
        "data-ui-path": "pages/books/remove",
        confirm: let.dialog,
    };
    let tab = {
        content: {
            kind: "Collection",
            props: {
                rowActions: [{does: "library.Remove", "data-ui-path": "pages/books/tab/remove"}],
                metadata: {rowActions: [let.decoy]},
            },
            children: [],
        },
    };
    let editor = {
        "pages/books/edit": "library.Save",
        "pages/books/bulk/flag": "library.Flag",
        "pages/books/node/flag": "library.Flag",
        "pages/books/remove": "library.Remove",
        "pages/books/confirm": "library.Remove",
        "pages/books/tab/remove": "library.Remove",
        "pages/books/toggle": "library.Toggle",
    };
    let bulk = ui_apply("list", "", [], [ui_const(let.flag), ui_call("availableActions", [])]);
    let nodes = ui_apply(
        "list",
        "",
        [],
        [
            ui_record(
                {
                    does: ui_const("library.Flag"),
                    "data-ui-path": ui_const("pages/books/node/flag"),
                },
            ),
        ],
    );
    let confirm = ui_apply("control", "Confirm", ["does"], [ui_const("library.Remove")]);
    let overlay = ui_apply(
        "control",
        "Overlay",
        ["data-ui-path"],
        [ui_const("pages/books/confirm"), let.confirm],
    );
    let confirmed = ui_record(
        {
            does: ui_const("library.Remove"),
            "data-ui-path": ui_const("pages/books/remove"),
            confirm: let.overlay,
        },
    );
    let collection = ui_apply(
        "control",
        "Collection",
        ["rowActions"],
        [ui_const(let.tab.content.props.rowActions)],
    );
    let tabs = ui_apply("list", "", [], [ui_record({content: let.collection})]);
    let tab_row = ui_record(
        {does: ui_const("library.Remove"), "data-ui-path": ui_const("pages/books/tab/remove")},
    );
    let tab_props = ui_record({rowActions: ui_apply("list", "", [], [let.tab_row])});
    let tab_collection = ui_record(
        {kind: ui_const("Collection"), props: let.tab_props, children: ui_const([])},
    );
    let tab_record = ui_record({content: let.tab_collection});
    let spread_tab = ui_apply("record", "", [""], [let.tab_record]);
    let tab_flag = put(let.flag, "data-ui-path", "pages/books/tab/flag");
    let tab_switch = {does: "library.Toggle", "data-ui-path": "pages/books/tab/toggle"};
    let toggle = {kind: "Toggle", props: {action: let.tab_switch}, children: []};
    let nested = {bulkActions: [let.tab_flag], items: [{node: let.toggle}]};
    let node_tab = put(let.tab.content, "props", let.nested);
    let typed_tab = ui_apply(
        "control",
        "Collection",
        ["bulkActions", "items"],
        [ui_const(let.nested.bulkActions), ui_const(let.nested.items)],
    );
    let inner = ui_apply("list", "", [], [ui_record({content: let.typed_tab})]);
    let branch = ui_apply(
        "record",
        "",
        ["content", ""],
        [ui_const(let.tab.content), ui_call("availableActions", [])],
    );
    let metadata = ui_record({metadata: ui_record({does: ui_const("library.Decoy")})});
    let branch_control = ui_apply(
        "record",
        "",
        ["content", ""],
        [let.collection, ui_call("availableActions", [])],
    );
    let meta_control = ui_record({metadata: let.collection});
    let replaced_tab = ui_apply(
        "record",
        "",
        ["content", ""],
        [let.collection, ui_const({content: {kind: "Text", props: {}, children: []}})],
    );
    let replaced_props = ui_apply(
        "record",
        "",
        ["", "content"],
        [ui_record({content: let.collection}), ui_const({kind: "Text", props: {}, children: []})],
    );
    let relabeled = ui_apply(
        "record",
        "",
        ["", "label"],
        [ui_record({content: let.collection}), ui_const("Books")],
    );

    scenario edit-spread {
        expect {
            edit_eligible(false, false);
            edit_eligible(true, false);
            edit_eligible(false, true);
            edit_eligible(true, true);
        }
    }

    scenario collection-spread {
        expect {
            collection_ready("");
            !collection_ready("form");
            !collection_ready("opener");
            !collection_ready("dialog");
            !collection_ready("list");
        }
    }

    scenario tab-controls {
        expect {
            sorted(pluck(nested_sites(ui_const([{content: let.node_tab}])), "path"))
                == ["pages/books/tab/flag", "pages/books/tab/toggle"];
            sorted(pluck(nested_sites(let.inner), "path"))
                == ["pages/books/tab/flag", "pages/books/tab/toggle"];
        }
    }

    scenario tab-replaced {
        expect {
            nested_sites(ui_apply("list", "", [], [let.replaced_tab])) == [];
            nested_sites(ui_apply("list", "", [], [let.replaced_props])) == [];
            pluck(nested_sites(ui_apply("list", "", [], [let.relabeled])), "path")
                == ["pages/books/tab/remove"];
        }
    }

    scenario tab-spread {
        expect {
            pluck(nested_sites(ui_apply("list", "", [], [let.branch])), "unresolved") == [true];
            nested_sites(ui_apply("list", "", [], [let.metadata])) == [];
            pluck(nested_sites(ui_apply("list", "", [], [let.branch_control])), "unresolved")
                == [true];
            nested_sites(ui_apply("list", "", [], [let.meta_control])) == [];
        }
    }

    scenario nested-spread {
        expect {
            editor_sites(
                let.bulk,
                let.nodes,
                ui_const([let.removal]),
                ui_apply("list", "", [], [let.tab_record]),
            )
                == let.editor;
            editor_sites(
                let.bulk,
                let.nodes,
                ui_const([let.removal]),
                ui_apply("list", "", [], [let.spread_tab]),
            )
                == let.editor;
        }
    }

    scenario nested-actions {
        expect {
            editor_sites(
                ui_const([let.flag]),
                ui_const([let.node]),
                ui_const([let.removal, {confirm: let.decoy}]),
                ui_const(
                    [let.tab, {metadata: let.tab}, {content: {props: let.tab.content.props}}],
                ),
            )
                == let.editor;
        }
    }

    scenario computed-controls {
        expect {
            editor_sites(let.bulk, let.nodes, ui_apply("list", "", [], [let.confirmed]), let.tabs)
                == let.editor;
        }
    }

    scenario row-confirmation {
        expect {
            sorted(pluck(discover([action_page(ui_const([let.removal]), ui_const([]))]), "path"))
                == ["pages/books/confirm", "pages/books/order", "pages/books/remove"];
        }
    }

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

/// These controls own distinct action lists.
component Editor() {
    <Column id="page">
      <Host id="list" name="Collection" />
      <Host id="graph" name="GraphEditorView" />
      <Host id="form" name="Form" />
    </Column>
}

/// The browser fixture and the command inventory read the same two hosts.
component Books() {
    <Column id="page">
      <Host id="filters" name="FilterBar" />
      <Host id="list" name="Collection" />
    </Column>
}
