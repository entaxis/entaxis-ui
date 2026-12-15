/// Interact with a checked finite preview without a renderer or a service.
package entaxis-ui-screen-headless;
use entaxis-ui, entaxis-ui-compose;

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

/// One path index and the expected keyboard events in order.
struct KeyboardPath {
    index: Int,
    events: List<Gesture>,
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
fn headless_screen(model: entaxis-ui-compose::Playback) -> List<json> {
    if model.code != "" || !has(model, "screen") {
        []
    } else {
        map(
            model.screen.sites,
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

/// A shortest prefix never contains a self-loop. A final same-option choice changes nothing and
/// cannot produce a native change event. Keep it in the separate DOM replay.
fn keyboard_paths(model: entaxis-ui-compose::Playback,
    paths: List<List<entaxis-ui-compose::Move>>) -> List<KeyboardPath> {
    let choices = pluck(filter(model.screen.sites, |s| s.control == "Choice"), "key");
    let indices = filter(
        range(len(paths)),
        |i| {
            let p = paths[i];
            let from = if len(p) > 1 { p[len(p) - 2].to } else { model.first };
            !contains(choices, last(p).id) || last(p).to != from
                || model.frames[from].values[last(p).id] != last(p).value
        },
    );
    map(indices, |i| {index: i, events: map(paths[i], |m| {id: m.id, value: m.value})})
}

/// Core derives the shortest refusal witness. The rejected operation has no graph edge.
fn refusal_witnesses(suite: json) -> List<String> {
    let ends = map(suite.scenarios, |s| last(s.steps));
    sorted(
        map(
            filter(ends, |step| default(step.refused, false)),
            |step| step["do"] + "/" + step.reason,
        ),
    )
}

/// Bind Core's steps using the same operation and argument checks as the preview. When two controls
/// issue the same command, either can witness it. The gesture paths check both.
fn replay_witnesses(model: entaxis-ui-compose::Playback, suite: json) -> Bool {
    let actions = filter(model.screen.sites, |s| has(s, "intent"));
    let nodes = from_entries(map(page_walk(model.screen.tree).nodes, |n| [n.id, n]));
    len(suite.scenarios) > 0 && all(
        suite.scenarios,
        |s| {
            let gestures = map(
                s.steps,
                |op| find(map(actions, |site| match_move(site, op, 0, nodes)), |m| m != null),
            );
            len(gestures) > 0 && !contains(gestures, null)
                && pluck(
                    headless_visits(model, map(gestures, |m| {id: m.id, value: m.value})),
                    "accepted",
                )
                    == [true] + map(s.steps, |op| !default(op.refused, false))
        },
    )
}

/// A browser checks the declared controls and the externally observable results of each path. The
/// original graph, command inputs and accepted and refused witnesses remain in Core.
fn playback_plan(model: entaxis-ui-compose::Playback, suite: json) -> json {
    let paths = headless_paths(model);
    if len(paths) == 0 || !replay_witnesses(model, suite) {
        {}
    } else {
        let keyboard = keyboard_paths(model, paths);
        let sites = model.screen.sites;
        let controls = from_entries(
            map(range(len(sites)), |i| [sites[i].key, {at: i, kind: sites[i].control}]),
        );
        {
            first: model.first,
            observed: headless_screen(model),
            paths: paths,
            keyboard: keyboard,
            // Structural ordinals only. A path can include an edited value or a row key.
            trace: map(
                keyboard,
                |k| {
                    let path = paths[k.index];
                    {
                        index: k.index,
                        state: last(path).to,
                        controls: map(path, |step| controls[step.id]),
                    }
                },
            ),
            refused: refusal_witnesses(suite),
        }
    }
}
