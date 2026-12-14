/// Interact with a checked finite preview without a renderer or a service.
package entaxis-ui-screen-headless;
use entaxis-ui-compose;

/// The value is omitted on buttons, dismissal and submission.
struct Gesture {
    id: String,
    value: String?,
}

/// A refusal is observable even though it has no edge in the model graph.
struct Visit {
    accepted: Bool,
    state: Int,
    values: Map<String, String>,
}

/// Keep every attempt, including a refused interaction. Never advance on a missing transition.
fn headless_visits(model: entaxis-ui-compose::Playback, steps: List<Gesture>) -> List<Visit> {
    let first = model.first;
    if model.code != "" || !contains(range(len(model.frames)), first) {
        []
    } else {
        fold(
            steps,
            [{state: first, accepted: true, values: model.frames[first].values}],
            |log, step| {
                let from = last(log).state;
                let move = find(
                    model.frames[from].moves,
                    |m| m.id == step.id && m.value == default(step.value, ""),
                );
                let to = if move == null { from } else { move.to };
                log + [{state: to, accepted: move != null, values: model.frames[to].values}]
            },
        )
    }
}

/// The public observation links each gesture and display to the same checked component identity.
fn headless_screen(screen: entaxis-ui-compose::Screen,
    model: entaxis-ui-compose::Playback) -> List<json> {
    if screen.code != "" || model.code != "" {
        []
    } else {
        map(
            screen.sites,
            |s| {
                let id = s.key;
                {
                    path: s.path,
                    control: s.control,
                    definition: s.definition,
                    values: map(model.frames, |frame| default(frame.values[id], null)),
                    actions: map(model.frames, |frame| filter(frame.moves, |m| m.id == id)),
                }
            },
        )
    }
}

/// A minimal prefix for each reachable state, followed by every enabled gesture there. Selection
/// and refusal remain in Core. This only converts the graph to target interaction IDs.
fn headless_paths(model: entaxis-ui-compose::Playback) -> List<List<entaxis-ui-compose::Move>> {
    let count = len(model.frames);
    if model.code != "" || count == 0 {
        []
    } else {
        let start = str(model.first);
        let reached = fixpoint(
            {paths: put({}, start, []), next: [model.first]},
            count + 1,
            |stage| {
                let paths = stage.paths;
                let added = flatten(
                    map(
                        stage.next,
                        |i| {
                            let moves = filter(model.frames[i].moves, |m| !has(paths, str(m.to)));
                            map(moves, |m| {id: str(m.to), path: paths[str(i)] + [m]})
                        },
                    ),
                );
                let first = map(group_by(added, |v| v.id), |g| g.rows[0]);
                {
                    paths: merge(paths, from_entries(map(first, |v| [v.id, v.path]))),
                    next: map(first, |v| last(v.path).to),
                }
            },
        );
        if len(reached.paths) != count {
            []
        } else {
            flatten(
                map(
                    range(count),
                    |i| map(model.frames[i].moves, |move| reached.paths[str(i)] + [move]),
                ),
            )
        }
    }
}
