/// Every field is either supplied or omitted. No values or owner records enter the world.
package entaxis-ui-creation;
layer world;

/// Draft coverage is independent of the collection's create, cancel and delete lifecycle.
domain creation;

/// A control in declaration order.
struct Field {
    key: String,
    required: Bool,
}

/// Both a blocked form and a permitted submission are observable terminal states.
enum Phase { draft, blocked, accepted }

/// A browser trial names its exact Core state and just the fields to populate.
struct Trial {
    state: Int,
    fields: List<String>,
    outcome: Phase,
}

/// The model checker stores one index per state into each column's dictionary.
struct DraftColumn {
    of: List<Int>,
    values: List<List<Bool>>,
}

/// The phase column shares state indices with the draft column.
struct PhaseColumn {
    of: List<Int>,
    values: List<Phase>,
}

/// Preserve Core state IDs, declaration order and both outcomes. Prefixes are never submissions.
fn replay(drafts: DraftColumn, phases: PhaseColumn) -> List<Trial> {
    let fields = profile().fields;
    map(
        filter(range(len(phases.of)), |i| phases.values[phases.of[i]] != "draft"),
        |i| {
            let present = drafts.values[drafts.of[i]];
            {
                state: i,
                fields: map(filter(range(len(fields)), |j| present[j]), |j| fields[j].key),
                outcome: phases.values[phases.of[i]],
            }
        },
    )
}

/// The form blocks submission if any mandatory control is empty.
fn submission(fields: List<Field>, present: List<Bool>) -> Phase {
    if any(range(len(fields)), |i| fields[i].required && !present[i]) {
        "blocked"
    } else {
        "accepted"
    }
}

/// Choose once per field in order, then observe whether the form allows submission.
#[domain(creation)]
system Draft {
    state {
        draft: List<Bool> = [];
        phase: Phase = "draft";
    }

    let width = len(profile().fields);

    invariant let.width >= 1 && let.width <= 8 && len(state.draft) <= let.width;
    invariant state.phase == "draft"
        || len(state.draft) == let.width
            && (state.phase == "accepted") == all(
                range(let.width),
                |i| !profile().fields[i].required || state.draft[i],
            );

    measure supplied = len(filter(state.draft, |present| present));

    operation choose(present: Bool) {
        require len(state.draft) < let.width else complete;
        update {
            draft: append(state.draft, present),
        }
    }

    operation submit() {
        require state.phase == "draft" else closed;
        require len(state.draft) == let.width else incomplete;
        update {
            phase: submission(profile().fields, state.draft),
        }
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 10;
        seed: 104729;
    }
}

/// Public names and flags only.
data-input profile {
    file: "profile.json";
}
