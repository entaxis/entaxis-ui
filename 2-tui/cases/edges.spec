systems 2

/// Rows at the edges: deep trees, wide characters, values that hold a terminal's own bytes, and
/// what a frame sends.
package entaxis-ui-terminal-cases;
use ui, entaxis-ui-terminal;

fn fresh() -> View {
    View {focus: "", cursor: null, drafts: {}, open: {}, tabs: {}, now: 0, heard: {}}
}

/// An element as a person reads it on a screen of that width.
fn rowsOf(n: ui::Instance, width: Int) -> List<String> {
    readable(map(rows(n, width, fresh(), null), |l| lineText(l, "")))
}

/// Lists in lists, `levels` deep.
fn nested(at: List<String>, level: Int, levels: Int) -> ui::Instance {
    let here = append(append(at, "list"), "item");
    box(
        at,
        "list",
        ui::InstanceKind.UnorderedList,
        [
            box(
                append(at, "list"),
                "item",
                ui::InstanceKind.ListItem,
                if level == levels {
                    [leaf(here, "text", ui::InstanceKind.Text, "level " + str(level))]
                } else {
                    [
                        leaf(here, "text", ui::InstanceKind.Text, "level " + str(level)),
                        nested(here, level + 1, levels),
                    ]
                },
            ),
        ],
    )
}

/// The line of a figure's past, one point after the other.
fn past(values: List<String?>) -> ui::Instance {
    ui::Instance {
        path: ["line"],
        id: "line",
        kind: ui::InstanceKind.Line,
        points: map(
            range(len(values)),
            |i| ui::ResolvedPoint {at: str(i), value: values[i]},
        ),
    }
}

/// How long something took or has run, or when it was.
fn time(id: String, since: Int?, until: Int?, asOf: Int?, at: Int?) -> ui::Instance {
    ui::Instance {
        path: ["screen", id],
        id: id,
        kind: ui::InstanceKind.Time,
        since: since,
        until: until,
        asOf: asOf,
        at: at,
    }
}

/// A cell with a figure, as its text.
fn figure(at: List<String>, id: String, text: String) -> ui::Instance {
    ui::Instance {
        path: append(at, id),
        id: id,
        kind: ui::InstanceKind.Cell,
        content: [ui::ResolvedRun {node: id, text: text}],
        figure: true,
    }
}

fn trip(id: String, name: String, stops: String, waited: String) -> ui::Instance {
    box(
        ["trips"],
        id,
        ui::InstanceKind.TableRow,
        [
            leaf(["trips", id], "name", ui::InstanceKind.Cell, name),
            figure(["trips", id], "stops", stops),
            figure(["trips", id], "waited", waited),
        ],
    )
}

/// The trips of a day with their figures and a row with what they come to.
fn trips() -> ui::Instance {
    box(
        [],
        "trips",
        ui::InstanceKind.Table,
        [
            box(
                ["trips"],
                "head",
                ui::InstanceKind.TableRow,
                [
                    leaf(["trips", "head"], "name", ui::InstanceKind.HeaderCell, "Van"),
                    leaf(["trips", "head"], "stops", ui::InstanceKind.HeaderCell, "Stops"),
                    leaf(["trips", "head"], "waited", ui::InstanceKind.HeaderCell, "Waited"),
                ],
            ),
            trip("1", "North 1", "4", "1 min 28 s"),
            trip("2", "North 2", "1\u{202f}200", "unknown"),
            trip("total", "Total", "1\u{202f}204", "1 min 28 s"),
        ],
    )
}

/// The cells of the widest row.
fn cellsUsed(rows: List<String>) -> Int {
    max(append(map(rows, |r| width(r)), 0))
}

system Edges {
    state { rows: List<String> = []; }

    operation nest(levels: Int, width: Int) {
        update { rows: rowsOf(nested([], 1, levels), width) };
    }

    operation say(text: String, width: Int) {
        update { rows: rowsOf(leaf([], "x", ui::InstanceKind.Text, text), width) };
    }

    operation remember(values: List<String?>) { update { rows: rowsOf(past(values), 40) }; }

    operation order(width: Int) { update { rows: rowsOf(orderTable([]), width) }; }
    operation drive(width: Int) { update { rows: rowsOf(trips(), width) }; }

    scenario a-table-without-room-for-its-columns {
        step order(width: 36);
        step expect {
            slice(state.rows, 0, 7) == [
                "Open orders",
                "Order        For      Price  State",
                "Bread and    Table 1  3.20   on time",
                "butter",
                "Soup of the  Table 1  6.50   late",
                "day with a",
                "roll",
            ];
        };
        // The columns would cut words now.
        step order(width: 30);
        step expect {
            slice(state.rows, 0, 9) == [
                "Open orders",
                "Order: Bread and butter",
                "For: Table 1",
                "Price: 3.20",
                "State: on time",
                "",
                "Order: Soup of the day with a",
                "       roll",
                "For: Table 1",
            ];
        };
    }

    scenario sixteen-levels {
        step nest(levels: 16, width: 80);
        step expect {
            len(state.rows) == 16;
            state.rows[1] == "  - level 2";
            state.rows[15] == "                              - level 16";
        };
        // Below 8 cells a level stands under its mark, so no row passes the edge.
        step nest(levels: 16, width: 24);
        step expect {
            state.rows[7] == "              - level 8";
            slice(state.rows, 8, 12) == ["                - ", "                level 9", "                - ", "                level 10"];
            cellsUsed(state.rows) <= 24;
        };
    }

    scenario a-wide-character-at-the-edge {
        step say(text: "abcdefghijklmn緑茶", width: 16);
        step expect { state.rows == ["abcdefghijklmn緑", "茶"]; };
        // One cell is left and the character takes two: it goes to the next row whole.
        step say(text: "abcdefghijklmno緑茶", width: 16);
        step expect { state.rows == ["abcdefghijklmno", "緑茶"]; };
    }

    scenario a-value-with-the-bytes-of-a-terminal {
        // Escape, the one-character CSI, bell, delete and the mark that turns the writing around.
        step say(text: "a\u{1b}[2Jb\u{9b}31mc\u{7}\u{7f} \u{202e}d", width: 40);
        step expect { state.rows == ["a\u{fffd}[2Jb\u{fffd}31mc\u{fffd}\u{fffd} \u{fffd}d"]; };
    }

    scenario figures-end-at-the-end-of-their-column {
        step drive(width: 40);
        step expect {
            state.rows == [
                "Van      Stops      Waited",
                "North 1      4  1 min 28 s",
                "North 2  1\u{202f}200     unknown",
                "Total    1\u{202f}204  1 min 28 s",
            ];
        };
        // Without room for the columns each figure stands behind its header.
        step drive(width: 18);
        step expect {
            slice(state.rows, 0, 4) == ["Van: North 1", "Stops: 4", "Waited: 1 min 28 s", ""];
        };
    }

    scenario the-past-of-a-figure {
        step remember(values: ["310", null, "9", "412"]);
        step expect { state.rows == ["310 ↗ 412"]; };
        step remember(values: ["2.5", "-3.5", null]);
        step expect { state.rows == ["2.5 ↘ -3.5"]; };
        // A duration in seconds and one in milliseconds are of one kind.
        step remember(values: ["2s", "2500ms"]);
        step expect { state.rows == ["2s ↗ 2500ms"]; };
        step remember(values: ["7"]);
        step expect { state.rows == ["7 → 7"]; };
        step remember(values: [null, null]);
        step expect { state.rows == []; };
        step remember(values: []);
        step expect { state.rows == []; };
    }

    scenario only-changed-rows-are-sent {
        step expect {
            bytes([], ["one", "", "three"])
                == "\u{1b}[0m\u{1b}[2J\u{1b}[1;1Hone\u{1b}[3;1Hthree";
            bytes(["one", "two"], ["one", "2"]) == "\u{1b}[2;1H\u{1b}[2K2";
            bytes(["one", "two"], ["one", "two"]) == "";
        };
    }
}

/// A list of what happened: one that ended, one that runs and one without a time.
#[extends(Screen)]
system Happened {
    state { asked: Int = 1798000060000; }

    let tree = box(
        [],
        "screen",
        ui::InstanceKind.Column,
        [
            time("began", null, null, null, 1798000004000),
            time("took", 1798000000000, 1798000003899, 1798000060000, null),
            time("runs", 1798000004000, null, state.asked, null),
            time("none", null, null, null, null),
        ],
    );

    operation answer(at: Int) { update { asked: at }; }

    let rows = filter(readable(state.frame), |r| r != "");

    scenario an-age-counts-on-between-two-answers {
        // The clock of the terminal is an hour ahead of the service.
        step clock(now: 1798003660000);
        step resize(width: 40, height: 10);
        step expect { let.rows == ["04:26:44 UTC", "3.8 s", "56 s"]; };
        step clock(now: 1798003663500);
        step expect { let.rows == ["04:26:44 UTC", "3.8 s", "59 s"]; };
        step clock(now: 1798003664000);
        step expect { let.rows == ["04:26:44 UTC", "3.8 s", "1 min 0 s"]; };
        // A new answer counts from its own time.
        step answer(at: 1798000065000);
        step expect { let.rows == ["04:26:44 UTC", "3.8 s", "1 min 1 s"]; };
        step clock(now: 1798003665000);
        step clock(now: 1798003667000);
        step expect { let.rows == ["04:26:44 UTC", "3.8 s", "1 min 3 s"]; };
        // The next day the time has its date.
        step clock(now: 1798070400000);
        step expect { let.rows[0] == "2026-12-23 04:26:44 UTC"; };
    }
}
