/// Evidence for the four-width comparison. Build the public graph and exercise the browser first.
package ui-screen;
layer world;
use ui-preview, ui-book-checks, entaxis-ui, entaxis-ui-compose, entaxis-ui-screen-headless,
    entaxis-ui-screen-tools, entaxis-ui-observations, entaxis-ui-evolve;

/// Cross-target acceptance of a public, finite interaction.
domain inspections;

/// One actual browser reading per state. Values are synthetic display strings only.
struct Capture {
    state: Int,
    values: Map<String, String>,
    nodes: List<entaxis-ui-observations::Observation>,
}

/// Each viewport replays every state and gesture from a fresh page.
struct Run {
    width: Int,
    height: Int,
    attempts: Int,
    paths: Int,
    views: List<Capture>,
    keyboard: List<entaxis-ui-screen-headless::KeyboardPath>,
}

/// Candidate zero is the untouched layout.
struct Trial {
    id: String,
    samples: List<entaxis-ui-evolve::Sample>,
}

/// Compare every display against the model and reject omissions, repeats and broken invariants.
fn matches_screen(model: entaxis-ui-compose::Playback, run: Run) -> Bool {
    let count = len(model.frames);
    model.code == "" && count > 0 && sorted(pluck(run.views, "state")) == range(count)
        && all(
            run.views,
            |v| {
                let results = screen_inspect(model.screen, v.nodes, []);
                v.values == model.frames[v.state].values && len(results) > 0
                    && all(results, |r| r.tested >= 5 && len(r.violations) == 0)
            },
        )
}

/// A candidate cannot win by making a control smaller. A fresh combination still needs review.
fn trial_choices(screen: entaxis-ui-compose::Screen, trials: List<Trial>) -> Map<String, Int> {
    let options = screen_tuning(screen);
    from_entries(map(trials, |t| [t.id, pick(t.samples, len(default(options[t.id], [])))]))
}

/// Damaged edges, a disconnected state and reduced graphs must never produce a preview.
fn rejects_damage(file: json) -> Bool {
    let g = file.graphs[0];
    let examples = [
        put(g, "bounds", put(g.bounds, "truncated", true)),
        put(g, "edges", [0, 0.5] + slice(g.edges, 2, len(g.edges))),
        put(g, "edges", [0, 0, 0, 0, 0, 1] + slice(g.edges, 6, len(g.edges))),
        put(g, "symmetry", {kind: "normal"}),
        put(g, "cut", [0]),
        put(g, "verdicts", [put(g.verdicts[0], "property", "different")]),
        put(g, "verdicts", [put(g.verdicts[0], "formula", "AG true")]),
    ];
    all(examples, |broken| books_preview(put(file, "graphs", [broken])) == {})
}

/// Both the model graph and actual captures are mandatory. No sample receipt stands in for them.
#[domain(inspections)]
system Screen {
    let source = books_screen();
    let graph = compiled();
    let model = screen_playback(let.source, let.graph);
    let paths = headless_paths(let.model);
    let visits = books_visits(let.model);
    let runs = measured();
    let variants = candidates();
    let keyboard = keyboard_paths(let.model, let.paths);
    let suite = derived_books();
    let exploration = walks();

    measure states = len(let.model.frames);

    measure components = len(let.source.sites);

    measure transitions = len(let.paths);

    measure keyboard_paths = len(let.keyboard);

    measure witnesses = len(let.suite.scenarios);

    measure refusal_witnesses = len(refusal_witnesses(let.suite));

    measure random_walks = let.exploration.walks;

    measure observations = sum(map(let.runs, |r| len(r.views)));

    measure trials = sum(map(let.variants, |t| len(t.samples)));

    scenario same-outcomes {
        expect {
            let.model.code == "";
            let.model.screen == let.source;
            measures.components == 20 && measures.states == 20 && measures.transitions == 88;
            len(screen_definitions(let.source)) == len(set(pluck(let.source.sites, "definition")));
            pluck(let.visits, "accepted") == [
                true,
                false,
                true,
                true,
                true,
                true,
                true,
                true,
                true,
                true,
                true,
            ];
            pluck(pluck(let.visits, "values"), "north")
                == [
                    "Available",
                    "Available",
                    "Available",
                    "Available",
                    "Available",
                    "Available",
                    "Available",
                    "On loan",
                    "On loan",
                    "On loan",
                    "On loan",
                ];
            last(let.visits).values.south == "On loan";
            all(
                let.runs,
                |r| r.paths == measures.transitions
                    && r.attempts == sum(map(let.paths, |p| len(p))),
            );
        }
    }

    scenario browser-evidence {
        expect {
            pluck(let.runs, "width") == [320, 375, 768, 1280];
            measures.observations == 80;
            !first(screen_readings(let.source, [[]], [])).passed;
            first(screen_readings(let.source, [[]], [])).reach == null;
            screen_readings(let.source, [[]], [[], []]) == [];
            first(screen_readings(let.source, [let.runs[0].views[0].nodes], [])).passed;
            all(let.runs, |r| matches_screen(let.model, r));
        }
    }

    scenario keyboard {
        expect {
            measures.keyboard_paths == 72 && measures.transitions - measures.keyboard_paths == 16;
            set(map(let.keyboard, |k| last(let.paths[k.index]).to)) == set(range(measures.states));
            pluck(let.runs, "width") == [320, 375, 768, 1280];
            all(let.runs, |r| r.keyboard == let.keyboard);
            pluck(playback_plan(let.model, let.suite).trace, "index")
                == pluck(let.keyboard, "index");
        }
    }

    scenario exploration {
        expect {
            measures.witnesses == 14;
            len(set(pluck(let.suite.scenarios, "name"))) == measures.witnesses;
            measures.refusal_witnesses == 4;
            refusal_witnesses(let.suite) == [
                "cancel/closed",
                "choose/closed",
                "edit/busy",
                "save/closed",
            ];
            replay_witnesses(let.model, let.suite);
            decl("system:ui-books/Library").explore == {seed: 104729, depth: 12};
            let.exploration.system == "ui-books/Library" && let.exploration.ok;
            let.exploration.states == measures.states && !let.exploration.truncated;
            let.exploration.skipped == [] && let.exploration.errors == [];
            measures.random_walks == 16 && let.exploration.refused > 0;
            len(keyboard_walks(let.model, 104729, 16, 12)) == 16;
            all(
                keyboard_walks(let.model, 104729, 16, 12),
                |path| len(path) == 12 && all(
                    headless_visits(let.model, map(path, |m| {id: m.id, value: m.value})),
                    |v| v.accepted,
                ),
            );
            keyboard_walks(let.model, 104729, 1, 12)
                == [first(keyboard_walks(let.model, 104729, 2, 12))];
            keyboard_walks(let.model, 104729, 2, 12) != keyboard_walks(let.model, 104730, 2, 12);
            keyboard_walks(let.model, 104729, 17, 12) == [];
            keyboard_walks(let.model, 104729, 16, 13) == [];
            keyboard_walks(let.model, -1, 16, 12) == [];
        }
    }

    scenario component-search {
        expect {
            measures.trials == 22;
            all(let.variants, |t| all(t.samples, |s| s.observations == 3));
            trial_choices(let.source, let.variants)
                == {catalog: 4, first: 4, second: 4, editNorth: 0, editSouth: 0};
        }
    }

    scenario reject-incomplete {
        expect {
            screen_playback(let.source, put(let.graph, "system", "other/Library")).frames == [];
            screen_playback(let.source, put(let.graph, "graphs", [])).frames == [];
            rejects_damage(let.graph);
            !matches_screen(let.model, put(let.runs[0], "views", []));
            !replay_witnesses(let.model, {scenarios: []});
            !replay_witnesses(let.model, {scenarios: [{steps: [{do: "save"}]}]});
            !replay_witnesses(let.model, {scenarios: [{steps: [{do: "missing", refused: true}]}]});
            screen_inspect(let.source, [let.runs[0].views[0].nodes[0]], []) == [];
            screen_inspect(
                let.source,
                map(
                    let.runs[0].views[0].nodes,
                    |n| if n.key == "#editNorth" { put(n, "parent", "#books") } else { n },
                ),
                [],
            )
                == [];
        }
    }
}

/// Measurements collected in isolated Chromium.
data-input measured {
    file: "build/books/browser.json";
    type: "List<Run>";
}

/// The existing Studio search supplies the actual trial measurements.
data-input candidates {
    file: "build/books/trials.json";
    type: "List<Trial>";
}

/// Core reruns the derived witnesses, including named refusals.
data-input derived_books {
    file: "build/books/derived.yaml";
    type: "json";
}

/// Bounded exploration with the seed declared on the owning system.
data-input walks {
    file: "build/books/walks.json";
    type: "json";
}
