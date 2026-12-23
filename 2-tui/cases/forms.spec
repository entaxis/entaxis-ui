systems 2

/// The forms of a screen that the desk and the conversation do not have: tabs, a choice, a menu of
/// days as bars, a meter, lists, terms, a quote, code and a link to another site.
package entaxis-ui-terminal-cases;
use ui, entaxis-ui-terminal;

fn named(
    at: List<String>,
    id: String,
    control: ui::Control,
    role: ui::Role?,
    name: String,
    children: List<ui::Instance>,
) -> ui::Instance {
    ui::Instance {
        path: append(at, id),
        id: id,
        kind: ui::InstanceKind.Column,
        role: role,
        control: control,
        name: name,
        children: children,
    }
}

fn option(at: List<String>, id: String, value: String, text: String) -> ui::Instance {
    ui::Instance {
        path: append(at, id),
        id: id,
        kind: ui::InstanceKind.Text,
        control: ui::Control.Option,
        value: value,
        text: text,
    }
}

fn bar(at: List<String>, id: String, text: String, value: String) -> ui::Instance {
    ui::Instance {
        path: append(at, id),
        id: id,
        kind: ui::InstanceKind.Bar,
        content: [ui::ResolvedRun {node: id, text: text}],
        value: value,
    }
}

fn forms() -> ui::Instance {
    let at = ["week"];
    let tabs = append(at, "views");
    let sales = append(tabs, "sales");
    let help = append(tabs, "help");
    box(
        [],
        "week",
        ui::InstanceKind.Column,
        [
            named(
                at,
                "views",
                ui::Control.Tabs,
                null,
                "Views",
                [
                    named(
                        tabs,
                        "sales",
                        ui::Control.Tab,
                        null,
                        "Sales",
                        [
                            ui::Instance {
                                path: append(sales, "span"),
                                id: "span",
                                kind: ui::InstanceKind.Column,
                                control: ui::Control.Choice,
                                name: "Show",
                                required: true,
                                children: [
                                    option(append(sales, "span"), "day", "day", "A day"),
                                    option(append(sales, "span"), "week", "week", "A week"),
                                    option(append(sales, "span"), "month", "month", "A month"),
                                ],
                            },
                            box(
                                sales,
                                "days",
                                ui::InstanceKind.BarList,
                                [
                                    bar(append(sales, "days"), "mon", "Monday", "120"),
                                    bar(append(sales, "days"), "tue", "Tuesday", "80"),
                                    bar(append(sales, "days"), "wed", "Wednesday", "7"),
                                ],
                            ),
                            ui::Instance {
                                path: append(sales, "goal"),
                                id: "goal",
                                kind: ui::InstanceKind.Text,
                                role: ui::Role.Meter,
                                name: "Goal of the week",
                                min: "0",
                                max: "500",
                                value: "207",
                                content: [ui::ResolvedRun {node: "goal", text: "207 of 500"}],
                            },
                        ],
                    ),
                    named(
                        tabs,
                        "help",
                        ui::Control.Tab,
                        null,
                        "Help",
                        [
                            box(
                                help,
                                "steps",
                                ui::InstanceKind.OrderedList,
                                [
                                    leaf(
                                        append(help, "steps"),
                                        "a",
                                        ui::InstanceKind.ListItem,
                                        "Count the cash and write the sum down.",
                                    ),
                                    leaf(
                                        append(help, "steps"),
                                        "b",
                                        ui::InstanceKind.ListItem,
                                        "Close the day.",
                                    ),
                                ],
                            ),
                            box(
                                help,
                                "words",
                                ui::InstanceKind.DescriptionList,
                                [
                                    box(
                                        append(help, "words"),
                                        "a",
                                        ui::InstanceKind.DescriptionGroup,
                                        [
                                            leaf(
                                                append(append(help, "words"), "a"),
                                                "t",
                                                ui::InstanceKind.DescriptionTerm,
                                                "Late",
                                            ),
                                            leaf(
                                                append(append(help, "words"), "a"),
                                                "d",
                                                ui::InstanceKind.DescriptionDetails,
                                                "The kitchen has had the order for more than half an hour.",
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            leaf(
                                help,
                                "said",
                                ui::InstanceKind.Quote,
                                "A guest who waits is a guest who tells others that they waited.",
                            ),
                            ui::Instance {
                                path: append(help, "code"),
                                id: "code",
                                kind: ui::InstanceKind.Text,
                                role: ui::Role.Code,
                                content: [
                                    ui::ResolvedRun {node: "code", text: "for day in week {\n    close(day);\n}"},
                                ],
                            },
                            ui::Instance {
                                path: append(help, "more"),
                                id: "more",
                                kind: ui::InstanceKind.Text,
                                content: [
                                    ui::ResolvedRun {node: "more", text: "More is in "},
                                    ui::ResolvedRun {
                                        node: "more",
                                        text: "the book of the house",
                                        inline: ui::InlineForm.Link,
                                        external: "https://example.org/book",
                                    },
                                    ui::ResolvedRun {node: "more", text: ", under "},
                                    ui::ResolvedRun {node: "more", text: "close", inline: ui::InlineForm.Code},
                                    ui::ResolvedRun {node: "more", text: "."},
                                ],
                            },
                        ],
                    ),
                ],
            ),
        ],
    )
}

#[extends(Screen)]
system Week {
    let tree: ui::Instance = forms();

    scenario a-choice-and-tabs {
        step resize(width: 60, height: 20);
        step receive(data: octets("\t\t\t ", "utf8"));
        step expect {
            state.drafts["week/views/sales/span"] == "week";
            readable(state.frame) == [
                "[Sales]   Help ",
                "Show*: ( ) A day  (x) A week  ( ) A month",
                "",
                "Monday    ████████████████████ 120",
                "Tuesday   █████████████░░░░░░░ 80",
                "Wednesday █░░░░░░░░░░░░░░░░░░░ 7",
                "Goal of the week: ████░░░░░░  207 of 500",
            ];
        };
        step receive(data: octets("\u{1b}[Z\u{1b}[Z\r", "utf8"));
        step expect {
            readable(state.frame) == [
                " Sales   [Help]",
                "1. Count the cash and write the sum down.",
                "2. Close the day.",
                "Late: The kitchen has had the order for more than half an",
                "      hour.",
                "| A guest who waits is a guest who tells others that they",
                "| waited.",
                "for day in week {",
                "    close(day);",
                "}",
                "More is in the book of the house <https://example.org/book>,",
                "under `close`.",
            ];
        };
    }

    scenario on-the-narrowest-terminal {
        step resize(width: 16, height: 14);
        step expect {
            readable(state.frame) == [
                "[Sales]   Help ",
                "Show*: ( ) A day",
                "       ( ) A week",
                "       ( ) A month",
                "",
                "Monday    120",
                "Tuesday   80",
                "Wednesday 7",
                "Goal of the",
                "week:",
                "  ████░░░░░░",
                "  207 of 500",
            ];
        };
    }
}
