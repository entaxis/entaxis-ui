/// A finite projection of an autosaving form. Each field has the owner's initial value and one
/// alternative. No value or owner record enters the model.
package entaxis-ui-autosave;
layer world;

/// Single-field saves against a disposable owner.
domain autosave;

/// Reflect the previous walk after adding each field. The closing step restores the baseline. Each
/// step changes one field, including the return to baseline.
fn cycle(fields: List<String>) -> List<String> {
    if len(fields) == 0 {
        []
    } else {
        fold(fields, [], |steps, k| steps + [k] + reverse(steps)) + [fields[len(fields) - 1]]
    }
}

examples cycle {
    case([]) => [];
    case(["a"]) => ["a", "a"];
    case(["a", "b"]) => ["a", "b", "a", "b"];
}

/// Each block starts at a distinct configuration. For a new field, walk the old tour with the field
/// off and then on. Cross between the tours at the initial configuration. At every other block in
/// the first tour, flip the new field and immediately flip back. This covers every directed
/// transition once and returns to the original configuration.
fn transition_cycle(fields: List<String>) -> List<String> {
    let blocks = fold(
        fields,
        [[]],
        |tour, k| {
            let last = len(tour) - 1;
            let joined = slice(tour, 0, last) + [tour[last] + [k]];
            [joined[0]] + map(slice(joined, 1, len(joined)), |steps| [k, k] + steps) + joined
        },
    );
    flatten(blocks)
}

examples transition_cycle {
    case([]) => [];
    case(["a"]) => ["a", "a"];
    case(["a", "b"]) => ["a", "b", "b", "a", "b", "a", "a", "b"];
}

/// Core derives the action domain from the initial map keys and a fresh identity. The fresh
/// identity must be refused. Every legitimate edit has an inverse.
#[domain(autosave)]
system Form {
    state {
        changed: Map<String, Bool> = from_entries(map(profile().fields, |k| [k, false]));
    }

    invariant len(state.changed) == len(profile().fields)
        && all(profile().fields, |k| has(state.changed, k));
    invariant all(keys(state.changed), |k| type_of(state.changed[k]) == "bool");

    measure differences = len(filter(keys(state.changed), |k| state.changed[k]));

    operation flip(field: String) {
        require has(state.changed, field) else unknown-field;
        update {
            changed: put(state.changed, field, !state.changed[field]),
        }
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 12;
        seed: 104729;
    }
}

/// Public control keys in declaration order.
data-input profile {
    file: "profile.json";
}
