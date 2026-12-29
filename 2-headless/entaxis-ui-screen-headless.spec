systems 2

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

/// Selecting the current option has no native change event. Keep these edges in the DOM replay.
fn keyboard_move(frame: entaxis-ui-compose::Frame, move: entaxis-ui-compose::Move,
    choices: List<String>) -> Bool {
    !contains(choices, move.id) || frame.values[move.id] != move.value
}

/// A state change on reselect would require a synthetic event. Reject the whole projection, even if
/// another control reaches the same destination or this edge occurs inside a prefix.
fn keyboard_possible(frames: List<entaxis-ui-compose::Frame>, choices: List<String>) -> Bool {
    all(
        range(len(frames)),
        |i| all(frames[i].moves, |m| m.to == i || keyboard_move(frames[i], m, choices)),
    )
}

examples keyboard_possible {
    case([{values: {size: "a"}, moves: [{id: "size", value: "a", to: 0}]}], ["size"]) => true;
    case(
        [
            {
                values: {size: "a"},
                moves: [{id: "size", value: "a", to: 1}, {id: "go", value: "", to: 1}],
            },
            {values: {size: "a"}, moves: []},
        ],
        ["size"],
    ) => false;
}

/// A shortest prefix never contains a self-loop.
fn keyboard_paths(model: entaxis-ui-compose::Playback,
    paths: List<List<entaxis-ui-compose::Move>>) -> List<KeyboardPath> {
    let choices = pluck(filter(model.screen.sites, |s| s.control == "Choice"), "key");
    let indices = filter(
        range(len(paths)),
        |i| {
            let p = paths[i];
            let from = if len(p) > 1 { p[len(p) - 2].to } else { model.first };
            keyboard_move(model.frames[from], last(p), choices)
        },
    );
    if keyboard_possible(model.frames, choices) {
        map(indices, |i| {index: i, events: map(paths[i], |m| {id: m.id, value: m.value})})
    } else {
        []
    }
}

/// Draw only enabled keyboard gestures from Core's checked graph. A terminal frame ends its walk.
/// The same seed and gesture order give every target the same sequence, including revisits.
fn keyboard_walks(model: entaxis-ui-compose::Playback, seed: Int, count: Int,
    depth: Int) -> List<List<entaxis-ui-compose::Move>> {
    if model.code != "" || !contains(range(len(model.frames)), model.first) || seed < 0
        || count < 1
        || count > 16
        || depth < 1
        || depth > 12 {
        []
    } else {
        let choices = pluck(filter(model.screen.sites, |s| s.control == "Choice"), "key");
        let enabled = map(model.frames, |f| filter(f.moves, |m| keyboard_move(f, m, choices)));
        map(
            range(count),
            |i| fold(
                range(depth),
                [],
                |path, j| {
                    let state = if len(path) == 0 { model.first } else { last(path).to };
                    let moves = enabled[state];
                    if len(moves) == 0 {
                        path
                    } else {
                        let pick = floor(uniform(seed, i * depth + j) * len(moves));
                        path + [moves[pick]]
                    }
                },
            ),
        )
    }
}

/// One shared numbering for keyboard witnesses and seeded walks. No IDs or values leave the host.
fn control_positions(model: entaxis-ui-compose::Playback) -> Map<String, json> {
    let sites = model.screen.sites;
    from_entries(map(range(len(sites)), |i| [sites[i].key, {at: i, kind: sites[i].control}]))
}

/// Keep the replay operands private. The public trace uses positions and control kinds only.
fn walk_plan(model: entaxis-ui-compose::Playback, seed: Int, count: Int, depth: Int) -> json {
    let paths = keyboard_walks(model, seed, count, depth);
    if len(paths) == 0 || any(paths, |p| len(p) == 0) {
        {}
    } else {
        let controls = control_positions(model);
        {
            seed: seed,
            depth: depth,
            paths: paths,
            keyboard: keyboard_paths(model, paths),
            trace: map(paths, |path| map(path, |m| put(controls[m.id], "state", m.to))),
        }
    }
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
        let controls = control_positions(model);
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
