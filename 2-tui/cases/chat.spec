systems 2

/// A conversation: what was said scrolls between a line above it and a field with several lines
/// below it.
package entaxis-ui-terminal-cases;
use ui, entaxis-ui-terminal;

fn chat(said: List<String>, drafts: Map<String, String>) -> ui::Instance {
    let at = ["chat"];
    let log = append(at, "said");
    let form = append(at, "ask");
    ui::Instance {
        path: at,
        id: "chat",
        kind: ui::InstanceKind.Column,
        actions: [press("earlier", "up", {}), press("cancel", "escape", {})],
        children: [
            leaf(at, "with", ui::InstanceKind.Text, "A talk with the kitchen"),
            ui::Instance {
                path: log,
                id: "said",
                kind: ui::InstanceKind.Scroll,
                role: ui::Role.Log,
                children: map(
                    range(len(said)),
                    |i| leaf(log, str(i), ui::InstanceKind.Text, said[i]),
                ),
            },
            ui::Instance {
                path: form,
                id: "ask",
                kind: ui::InstanceKind.Column,
                role: ui::Role.Group,
                control: ui::Control.Form,
                name: "Say something",
                actions: [
                    ui::ResolvedAction {
                        event: ui::UiEvent.Submit,
                        action: "send",
                        arguments: {text: default(drafts["chat/ask/text"], "")},
                    },
                ],
                children: [
                    ui::Instance {
                        path: append(form, "text"),
                        id: "text",
                        kind: ui::InstanceKind.Text,
                        role: ui::Role.Field,
                        control: ui::Control.TextField,
                        name: "You",
                        required: true,
                        rows: 3,
                    },
                ],
            },
        ],
    }
}

/// The other end of the talk.
system Kitchen {
    state {
        said: List<String> = [];
        last: String = "";
    }

    /// The field's next text.
    event Draft { field: String; text: String; }

    operation act(action: String, arguments: Map<String, Any>) {
        let text = default(arguments.text, "");
        emit Draft {field: "chat/ask/text", text: if action == "earlier" { state.last } else { "" }}
        when action != "cancel";
        update {
            said: if action == "send" { append(state.said, "You: " + text) }
                else if action == "cancel" { append(state.said, "Stopped.") }
                else { state.said },
            last: if action == "send" { text } else { state.last },
        };
    }

    operation hear(text: String) {
        update { said: append(state.said, "Kitchen: " + text) };
    }
}

#[extends(Screen)]
system Chat {
    part kitchen: Kitchen {};

    let tree: ui::Instance = chat(parts.kitchen.said, state.drafts);

    deliver {
        Acted: [kitchen.act];
    }

    #[on([{system: Kitchen, event: Draft}])]
    operation write(field: String, text: String) {
        update { drafts: put(state.drafts, field, text), cursor: null, show: true };
    }

    scenario the-end-stays-in-view {
        step resize(width: 40, height: 10);
        step receive(data: octets("Is the soup ready?\r", "utf8"));
        step expect {
            parts.kitchen.last == "Is the soup ready?";
            // The program emptied the field.
            readable(state.frame) == [
                "A talk with the kitchen",
                "You: Is the soup ready?",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "You*:  ",
            ];
        };
        step kitchen.hear(text: "In two minutes.");
        step kitchen.hear(text: "The roll is in the oven, and the soup waits for it.");
        step kitchen.hear(text: "It is on its way.");
        step kitchen.hear(text: "Did it come?");
        step expect {
            readable(state.frame) == [
                "A talk with the kitchen",
                "You: Is the soup ready?",
                "Kitchen: In two minutes.",
                "Kitchen: The roll is in the oven, and",
                "the soup waits for it.",
                "Kitchen: It is on its way.",
                "Kitchen: Did it come?",
                "",
                "",
                "You*:  ",
            ];
        };
        step kitchen.hear(text: "Hello?");
        step kitchen.hear(text: "Anybody there?");
        step expect {
            state.follow;
            slice(readable(state.frame), 1, 9) == [
                "Kitchen: In two minutes.",
                "Kitchen: The roll is in the oven, and",
                "the soup waits for it.",
                "Kitchen: It is on its way.",
                "Kitchen: Did it come?",
                "Kitchen: Hello?",
                "Kitchen: Anybody there?",
                "",
            ];
        };
        // The reader went up: what comes in moves nothing.
        step receive(data: octets("\u{1b}[5~", "utf8"));
        step kitchen.hear(text: "I ask the cook.");
        step expect {
            !state.follow;
            readable(state.frame)[1] == "You: Is the soup ready?";
        };
        // At the end again it follows again.
        step receive(data: octets("\u{1b}[6~", "utf8"));
        step expect { state.follow; };
        step kitchen.hear(text: "Two more minutes.");
        step expect {
            readable(state.frame)[7] == "Kitchen: Two more minutes.";
        };
    }

    scenario a-field-with-several-lines {
        step resize(width: 40, height: 10);
        // Ctrl-J is a line break, and so are those of a paste. A plain Enter sends.
        step receive(data: octets("Table 1\n\u{1b}[200~one tea\r\ntwo\tsoups\u{1b}[201~", "utf8"));
        step expect {
            state.drafts["chat/ask/text"] == "Table 1\none tea\ntwo soups";
            slice(readable(state.frame), 2, 5) == ["You*: Table 1", "      one tea", "      two soups "];
        };
        // It shows three rows, the ones around the cursor.
        step receive(data: octets("\nand a roll", "utf8"));
        step expect {
            slice(readable(state.frame), 2, 5) == ["You*: one tea", "      two soups", "      and a roll "];
        };
        step receive(data: octets("\u{1b}[H\u{1b}[3~A\u{1b}[C\u{1b}[C\u{1b}[C\u{7f}\u{1b}[F.", "utf8"));
        step expect {
            state.drafts["chat/ask/text"] == "Table 1\none tea\ntwo soups\nAnda roll.";
        };
        step receive(data: octets("\r", "utf8"));
        step expect {
            parts.kitchen.last == "Table 1\none tea\ntwo soups\nAnda roll.";
            state.drafts["chat/ask/text"] == "";
        };
        // The arrow has no use in the field, so it takes the action that names it: the last text
        // comes back.
        step receive(data: octets("\u{1b}[A", "utf8"));
        step expect { state.drafts["chat/ask/text"] == parts.kitchen.last; };
    }

    scenario an-escape-alone {
        step resize(width: 40, height: 10);
        step receive(data: octets("\u{1b}", "utf8"));
        step expect { parts.kitchen.said == []; present(state.deadline); };
        step at 1;
        step expect { parts.kitchen.said == ["Stopped."]; state.deadline == null; };
        // The same byte before the rest of a sequence is no key of its own.
        step receive(data: octets("\u{1b}", "utf8"));
        step receive(data: octets("[6~", "utf8"));
        step at 2;
        step expect { parts.kitchen.said == ["Stopped."]; };
    }
}
