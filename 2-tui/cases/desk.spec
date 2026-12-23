systems 2

/// The screen of the closing test: a desk that closes its day.
package entaxis-ui-terminal-cases;
use ui, entaxis-ui-terminal;

struct Order {
    name: String;
    guest: String;
    price: String;
    late: Bool;
}

fn orders() -> List<Order> {
    [
        Order {name: "Bread and butter", guest: "Table 1", price: "3.20", late: false},
        Order {name: "Soup of the day with a roll", guest: "Table 1", price: "6.50", late: true},
        Order {name: "緑茶 green tea", guest: "Table 2", price: "2.80", late: false},
        Order {name: "Omelette", guest: "Table 2", price: "8.90", late: false},
        Order {name: "Apple pie", guest: "Table 3", price: "4.10", late: false},
        Order {name: "Coffee", guest: "Table 3", price: "2.40", late: false},
        Order {name: "Water", guest: "Table 4", price: "1.90", late: false},
        Order {name: "Risotto with mushrooms", guest: "Table 4", price: "12.40", late: true},
        Order {name: "Salad", guest: "Table 5", price: "7.30", late: false},
        Order {name: "Rye bread", guest: "Table 5", price: "2.10", late: false},
        Order {name: "Lentil stew", guest: "Table 6", price: "7.80", late: false},
        Order {name: "Pear juice", guest: "Table 6", price: "3.00", late: false},
        Order {name: "Cheese plate", guest: "Table 7", price: "9.60", late: false},
    ]
}

fn orderRow(at: List<String>, i: Int, o: Order) -> ui::Instance {
    let here = append(at, str(i));
    box(
        at,
        str(i),
        ui::InstanceKind.TableRow,
        [
            leaf(here, "name", ui::InstanceKind.Cell, o.name),
            leaf(here, "guest", ui::InstanceKind.Cell, o.guest),
            leaf(here, "price", ui::InstanceKind.Cell, o.price),
            ui::Instance {
                path: append(here, "state"),
                id: "state",
                kind: ui::InstanceKind.Cell,
                content: [ui::ResolvedRun {node: "state", text: if o.late { "late" } else { "on time" }}],
                tone: if o.late { "warn" } else { "ok" },
            },
        ],
    )
}

fn orderTable(at: List<String>) -> ui::Instance {
    let here = append(at, "orders");
    let head = append(here, "head");
    box(
        at,
        "orders",
        ui::InstanceKind.Table,
        flatten([
            [
                leaf(here, "caption", ui::InstanceKind.Caption, "Open orders"),
                box(
                    here,
                    "head",
                    ui::InstanceKind.TableRow,
                    [
                        leaf(head, "name", ui::InstanceKind.HeaderCell, "Order"),
                        leaf(head, "guest", ui::InstanceKind.HeaderCell, "For"),
                        leaf(head, "price", ui::InstanceKind.HeaderCell, "Price"),
                        leaf(head, "state", ui::InstanceKind.HeaderCell, "State"),
                    ],
                ),
            ],
            map(range(len(orders())), |i| orderRow(here, i + 1, orders()[i])),
        ]),
    )
}

/// The screen of a desk: a text, a table, a form with a field, a checkbox and two buttons, and a
/// disclosure.
fn desk(state: String, drafts: Map<String, String>) -> ui::Instance {
    let at = ["desk"];
    let form = append(at, "close");
    ui::Instance {
        path: at,
        id: "desk",
        kind: ui::InstanceKind.Column,
        children: [
            ui::Instance {
                path: append(at, "title"),
                id: "title",
                kind: ui::InstanceKind.Heading,
                role: ui::Role.Heading,
                content: [ui::ResolvedRun {node: "title", text: "The day at the desk"}],
            },
            leaf(
                at,
                "about",
                ui::InstanceKind.Text,
                "A day closes when each order is paid. An order that is late keeps its place in the list until the kitchen has sent it.",
            ),
            box(
                at,
                "now",
                ui::InstanceKind.Row,
                [
                    leaf(append(at, "now"), "label", ui::InstanceKind.Text, "The day is"),
                    badge(append(at, "now"), "state", state, if state == "open" { "ok" } else { "neutral" }),
                ],
            ),
            orderTable(at),
            ui::Instance {
                path: form,
                id: "close",
                kind: ui::InstanceKind.Column,
                role: ui::Role.Group,
                control: ui::Control.Form,
                name: "Close the day",
                actions: [
                    ui::ResolvedAction {
                        event: ui::UiEvent.Submit,
                        action: "close",
                        stroke: "ctrl-s",
                        arguments: {
                            note: default(drafts["desk/close/note"], ""),
                            tell: default(drafts["desk/close/tell"], "false"),
                        },
                    },
                ],
                children: [
                    ui::Instance {
                        path: append(form, "note"),
                        id: "note",
                        kind: ui::InstanceKind.Text,
                        role: ui::Role.Field,
                        control: ui::Control.TextField,
                        name: "Note",
                        required: true,
                        text: "What the next shift has to know.",
                    },
                    ui::Instance {
                        path: append(form, "tell"),
                        id: "tell",
                        kind: ui::InstanceKind.Text,
                        role: ui::Role.Checkbox,
                        control: ui::Control.Checkbox,
                        content: [ui::ResolvedRun {node: "tell", text: "Tell the kitchen"}],
                    },
                    box(
                        form,
                        "buttons",
                        ui::InstanceKind.Row,
                        [
                            button(append(form, "buttons"), "send", ui::Control.SubmitButton, "Close the day", []),
                            button(
                                append(form, "buttons"),
                                "again",
                                ui::Control.ActionButton,
                                "Open it again",
                                [press("open", "o", {})],
                            ),
                        ],
                    ),
                ],
            },
            ui::Instance {
                path: append(at, "help"),
                id: "help",
                kind: ui::InstanceKind.Column,
                role: ui::Role.Group,
                control: ui::Control.Disclosure,
                name: "What closing does",
                children: [
                    leaf(
                        append(at, "help"),
                        "text",
                        ui::InstanceKind.Text,
                        "The orders of the day go to the books, and the desk takes no new one until it opens again.",
                    ),
                ],
            },
        ],
    }
}

/// The program behind the screen: the day and what the last person wrote about it.
system Day {
    state {
        phase: String = "open";
        note: String = "";
        told: Bool = false;
    }

    operation act(action: String, arguments: Map<String, Any>) {
        update {
            phase: if action == "close" { "closed" } else { "open" },
            note: default(arguments.note, ""),
            told: arguments.tell == "true",
        };
    }
}

#[extends(Screen)]
system Desk {
    part day: Day {};

    let tree: ui::Instance = desk(parts.day.phase, state.drafts);

    deliver {
        Acted: [day.act];
    }

    /// The closing test of records/terminal-design.md §6: the keys as a terminal sends them, on 80
    /// columns and 24 rows.
    scenario closes-the-day {
        step resize(width: 80, height: 24);
        step expect {
            readable(state.frame) == [
                "The day at the desk",
                "A day closes when each order is paid. An order that is late keeps its place in",
                "the list until the kitchen has sent it.",
                "The day is  [open]",
                "",
                "Open orders",
                "Order                        For      Price  State",
                "Bread and butter             Table 1  3.20   on time",
                "Soup of the day with a roll  Table 1  6.50   late",
                "緑茶 green tea               Table 2  2.80   on time",
                "Omelette                     Table 2  8.90   on time",
                "Apple pie                    Table 3  4.10   on time",
                "Coffee                       Table 3  2.40   on time",
                "Water                        Table 4  1.90   on time",
                "Risotto with mushrooms       Table 4  12.40  late",
                "Salad                        Table 5  7.30   on time",
                "Rye bread                    Table 5  2.10   on time",
                "Lentil stew                  Table 6  7.80   on time",
                "Pear juice                   Table 6  3.00   on time",
                "Cheese plate                 Table 7  9.60   on time",
                "",
                "Note*:  ",
                "  What the next shift has to know.",
                "[ ] Tell the kitchen",
            ];
        };
        step receive(data: octets("Kei", "utf8"));
        step receive(data: bytes_octets([195]));
        step receive(data: bytes_octets([169]));
        step expect { state.drafts["desk/close/note"] == "Keié"; };
        step receive(data: octets("\t \t", "utf8"));
        step expect {
            state.drafts["desk/close/tell"] == "true";
            state.focus == "desk/close/buttons/send";
            // The button was below the last row: the rows went up until it showed.
            slice(readable(state.frame), 20, 24) == [
                "Note*: Keié",
                "  What the next shift has to know.",
                "[x] Tell the kitchen",
                "[ Close the day  ctrl-s ]  [ Open it again  o ]",
            ];
        };
        step receive(data: octets("\r", "utf8"));
        step expect {
            parts.day.phase == "closed";
            parts.day.note == "Keié";
            parts.day.told;
            readable(state.frame)[2] == "The day is  [closed]";
        };
        // The key that the other button names, from wherever the focus is.
        step receive(data: octets("o", "utf8"));
        step expect { parts.day.phase == "open"; readable(state.frame)[2] == "The day is  [open]"; };
    }

    scenario a-form-that-misses-a-value {
        step resize(width: 80, height: 24);
        step receive(data: octets("\t\t", "utf8"));
        step expect { state.focus == "desk/close/buttons/send"; };
        step receive(data: bytes_octets([19]));
        step expect { parts.day.phase == "open"; state.focus == "desk/close/note"; };
        step receive(data: octets("ok\r", "utf8"));
        step expect { parts.day.phase == "closed"; parts.day.note == "ok"; };
    }

    scenario on-a-narrow-terminal {
        step resize(width: 40, height: 12);
        step expect {
            readable(state.frame) == [
                "The day at the desk",
                "A day closes when each order is paid. An",
                "order that is late keeps its place in",
                "the list until the kitchen has sent it.",
                "The day is  [open]",
                "",
                "Open orders",
                "Order            For      Price  State",
                "Bread and        Table 1  3.20   on time",
                "butter",
                "Soup of the day  Table 1  6.50   late",
                "with a roll",
            ];
        };
        step receive(data: octets("\u{1b}[6~", "utf8"));
        step expect {
            slice(readable(state.frame), 0, 2) == ["with a roll", "緑茶 green tea   Table 2  2.80   on time"];
        };
        // Shift-Tab goes from the first control to the last, and Enter opens it: all of it shows.
        step receive(data: octets("\u{1b}[Z\r", "utf8"));
        step expect {
            readable(state.frame) == [
                "Pear juice       Table 6  3.00   on time",
                "Cheese plate     Table 7  9.60   on time",
                "",
                "Note*: ",
                "  What the next shift has to know.",
                "[ ] Tell the kitchen",
                "[ Close the day  ctrl-s ]",
                "[ Open it again  o ]",
                "v What closing does",
                "  The orders of the day go to the books,",
                "  and the desk takes no new one until it",
                "  opens again.",
            ];
        };
        // Another size: the control with the focus stays in view.
        step resize(width: 80, height: 12);
        step expect {
            slice(readable(state.frame), 9, 12) == [
                "v What closing does",
                "  The orders of the day go to the books, and the desk takes no new one until it",
                "  opens again.",
            ];
        };
        step resize(width: 15, height: 12);
        step expect { readable(state.frame) == ["Enlarge window"]; };
        // No key reaches a control that does not show.
        step receive(data: octets("\r", "utf8"));
        step expect { state.open["desk/help"]; };
    }

    scenario ctrl-c-ends {
        step resize(width: 80, height: 24);
        step receive(data: bytes_octets([3]));
        step expect { events[len(events) - 1].event == "Ended"; };
    }
}
