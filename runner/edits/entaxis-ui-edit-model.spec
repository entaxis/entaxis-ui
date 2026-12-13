/// One editor, instantiated by the caller's data. The graph enumerates prefixes of a draft, in
/// declaration order. It does not impose that order on real users.
package entaxis-ui-edit-model;
layer world;

/// Lifecycle and input partitions of a partial edit.
domain editor;

/// Independent inputs and expected values of a control.
struct Field {
    key: String,
    initial: String,
    change: String,
    canonical: String,
    required: Bool,
    invalid: String?,
    conflict: String?,
}

/// Initial occupancy of optional controls.
enum Setup { sparse, full }

/// Equivalent input classes for a single control.
enum Intent { keep, change, clear, invalid, conflict }

/// Observable state of the editor.
enum Phase { closed, editing, unchanged, saved, invalid, conflict }

/// Only optional populated fields may be cleared. A conflict requires an owner uniqueness rule.
fn allowed(field: Field, setup: String, intent: String) -> Bool {
    if intent == "clear" {
        setup == "full" && !field.required
    } else if intent == "conflict" {
        field.conflict != null
    } else if intent == "invalid" {
        field.invalid != null
    } else {
        contains(["keep", "change"], intent)
    }
}

/// Determine the expected result independently of browser feedback.
fn decision(xs: List<String>) -> String {
    if contains(xs, "invalid") {
        "invalid"
    } else if contains(xs, "conflict") {
        "conflict"
    } else if all(xs, |x| x == "keep") {
        "unchanged"
    } else {
        "saved"
    }
}

examples decision {
    case(["keep"]) => "unchanged";
    case(["change", "clear"]) => "saved";
    case(["conflict"]) => "conflict";
    case(["conflict", "invalid"]) => "invalid";
}

/// A rejected draft never alters the expected owner state.
fn representative(s: Field, action: String, full: Bool, stored: Bool) -> String {
    if action == "keep" {
        if full || s.required { s.initial } else { "" }
    } else if action == "change" {
        if stored { s.canonical } else { s.change }
    } else if action == "invalid" {
        default(s.invalid, "")
    } else if action == "conflict" {
        default(s.conflict, "")
    } else {
        ""
    }
}

/// Browser replay needs the shape of the finite domain. Keep samples with the private driver.
fn replay_profile() -> Any {
    {
        path: profile().path,
        fields: map(
            profile().fields,
            |f| {
                key: f.key,
                required: f.required,
                initial: "",
                change: "",
                canonical: "",
                invalid: if f.invalid == null { null } else { "" },
                conflict: if f.conflict == null { null } else { "" },
            },
        ),
    }
}

/// Decode one column of the Core model-check graph, including dictionary compression.
fn column(graph: Any, name: String) -> List<Any> {
    let field = filter(graph.fields, |f| f.name == name)[0];
    map(field.of, |i| field.values[i])
}

/// Project only completed submits. Graph reachability and exploration bounds belong to Core.
fn replay(graph: Any) -> List<Any> {
    let drafts = column(graph, "draft");
    let phases = column(graph, "phase");
    let setups = column(graph, "setup");
    let fields = profile().fields;
    map(
        filter(range(len(phases)), |i| !contains(["closed", "editing"], phases[i])),
        |i| {
            let full = setups[i] == "full";
            let xs = drafts[i];
            let saved = phases[i] == "saved";
            {
                state: i,
                path: profile().path,
                setup: setups[i],
                outcome: phases[i],
                inputs: from_entries(map(range(len(fields)), |k| [fields[k].key, xs[k]])),
                draft: from_entries(
                    map(
                        range(len(fields)),
                        |k| [fields[k].key, representative(fields[k], xs[k], full, false)],
                    ),
                ),
                expected: from_entries(
                    map(
                        range(len(fields)),
                        |k| [
                            fields[k].key,
                            representative(
                                fields[k],
                                if saved { xs[k] } else { "keep" },
                                full,
                                true,
                            ),
                        ],
                    ),
                ),
            }
        },
    )
}

/// Shortest submit witnesses are replayed first. Other derived scenarios include refused model
/// actions, cancellations and intermediate states that do not submit any browser form.
fn witnesses(suite: Any) -> List<Any> {
    flatten(
        map(
            suite.scenarios,
            |s| {
                let submits = filter(
                    s.steps,
                    |step| step.do == "submit" && !default(step.refused, false),
                );
                let choices = filter(s.steps, |step| step.do == "choose");
                if len(submits) == 0 {
                    []
                } else {
                    [
                        {
                            name: s.name,
                            setup: s.steps[0].input.setup,
                            intents: map(
                                slice(choices, 0, len(profile().fields)),
                                |step| step.input.intent,
                            ),
                        },
                    ]
                }
            },
        ),
    )
}

/// A fresh open uses a seeded record, and reset returns to the same start for the next trial.
#[domain(editor)]
system Editor {
    state {
        setup: Setup = "sparse";
        phase: Phase = "closed";
        draft: List<String> = [];
    }

    let width = len(profile().fields);

    invariant let.width > 0 && len(state.draft) <= let.width;
    invariant state.phase != "closed" || len(state.draft) == 0;
    invariant all(
        range(len(state.draft)),
        |i| allowed(profile().fields[i], state.setup, state.draft[i]),
    );
    invariant contains(["closed", "editing"], state.phase)
        || len(state.draft) == let.width && state.phase == decision(state.draft);

    measure changed = len(filter(state.draft, |x| x != "keep"));

    measure writes = if contains(["saved", "conflict"], state.phase) { 1 } else { 0 };

    operation open(setup: Setup) {
        require state.phase == "closed" else already-open;
        update {
            setup: setup,
            phase: "editing",
        }
    }

    operation choose(intent: Intent) {
        require state.phase == "editing" else not-editing;
        require len(state.draft) < let.width else complete;
        require allowed(profile().fields[len(state.draft)], state.setup, intent) else inapplicable;
        update {
            draft: append(state.draft, intent),
        }
    }

    operation submit() {
        require state.phase == "editing" else not-editing;
        require len(state.draft) == let.width else incomplete;
        update {
            phase: decision(state.draft),
        }
    }

    operation reset() {
        require state.phase != "closed" else already-closed;
        update {
            setup: "sparse",
            phase: "closed",
            draft: [],
        }
    }

    scenario cancel {
        step open(setup: "full");
        step choose(intent: "change");
        step reset();
        expect {
            state.phase == "closed" && len(state.draft) == 0 && measures.writes == 0;
        }
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 16;
        seed: 104729;
    }
}

/// The fixture or checked application's finite domain. No application source is generated.
data-input profile {
    file: "profile.json";
}
