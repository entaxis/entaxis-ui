/// Verify the files emitted by one execution of ui-exercise. The collector world does not read the
/// files it is trying to create.
package ui-results;
layer world;
use entaxis-ui-fitting;

/// Observable CLI results for a new page, model examples and a fitted web layout.
domain results;

/// Only a successful trace from this exact model and scenario counts as evidence.
fn completed(run: json, name: String, value: String, revision: Int) -> Bool {
    run.system == "entaxis-ui-form/ProfileForm" && run.scenario == name && run.ok
        && run.failures == []
        && run.state == {value: value, revision: revision, pending: ""}
}

/// Duplicate witnesses cannot make up for a missing one.
fn witnesses(suite: json) -> Bool {
    let names = pluck(suite.scenarios, "name");
    len(names) == 17 && len(set(names)) == len(names)
        && all(suite.scenarios, |s| s.name != "" && len(s.steps) > 0)
}

/// Check every improvement, including the score at the proposed layout.
fn improving(scores: List<Int>) -> Bool {
    len(scores) > 0 && all(range(len(scores) - 1), |i| scores[i] > scores[i + 1])
}

examples improving {
    case([]) => false;
    case([10]) => true;
    case([10, 9, 8]) => true;
    case([10, 10, 8]) => false;
    case([10, 8, 9]) => false;
}

/// The CLI must pass the selected width through to both searches. The independently enumerated grid
/// supplies the optimum. The typed trace also has to match the model at each step.
fn optimum(width: Int, expected: Int, grid: json, path: entaxis-ui-fitting::FitReport) -> Bool {
    let report = eui_fit_climb({min_card: width, gap: 16, groups: [2, 3, 2, 7]});
    grid.system == "entaxis-ui-fitting/Fit" && grid.candidates == 42
        && grid.objective == "compact"
        && grid.sense == "minimize"
        && report == path
        && improving(pluck(path.trace, "score"))
        && (if expected == 0 {
            grid.feasible == 0 && grid.best == null && !path.best.feasible && path.layout == null
        } else {
            grid.feasible > 0 && grid.best != null && grid.best.value == expected
                && path.best.score == expected
                && path.best.feasible
                && path.layout != null
                && path.layout.name == "tiles"
        })
}

/// The user asks the installed tool for these results, independently of the model's own tests.
#[domain(results)]
system Commands {
    let run = walked();

    scenario starter {
        expect {
            contains(page(), "<title>Hello, world.</title>");
            !contains(page(), "<script");
            heading().id == "title" && heading().role == "heading";
            heading().text == "Hello, world." && !contains(to_json(heading()), "<h1");
        }
    }

    scenario repair {
        expect {
            contains(colors(), "rgb(13,77,145)");
            repaired() == replace(page(), "world", "&lt;b&gt;A &amp; B&lt;/b&gt;");
        }
    }

    scenario stylesheet {
        expect {
            styled() == replace(
                replace(
                    page(),
                    "</head>",
                    "<link rel=\"stylesheet\" href=\"entaxis.ui.css\"></head>",
                ),
                "<body",
                "<body data-entaxis-page=\"index.html\"",
            );
        }
    }

    scenario readme {
        expect {
            len(split(tabs(), "type=\"radio\"")) == 3;
            len(split(tabs(), " checked")) == 2;
            !contains(tabs(), "<script");
        }
    }

    scenario examples {
        expect {
            completed(saved(), "save", "Mira", 2);
            completed(refused(), "refuse", "Ada", 2);
            completed(retried(), "retry", "Lee", 4);
        }
    }

    scenario exploration {
        expect {
            checked().ok && checked().system == "entaxis-ui-form/ProfileForm";
            witnesses(derived());
            let.run.system == "entaxis-ui-form/ProfileForm" && let.run.ok;
            let.run.walks == 100 && !let.run.truncated && let.run.errors == [];
            let.run.skipped == [] && let.run.states == 7;
            all(checked().properties, |p| p.checked && p.states == let.run.states && p.cut == 0);
        }
    }

    scenario layouts {
        expect {
            optimum(320, 10766, grid320(), climb320());
            optimum(360, 11406, grid360(), climb360());
            optimum(385, 0, grid385(), climb385());
        }
    }
}

data-input tabs {
    file: "build/commands/readme.html";
    type: "string";
}

data-input saved {
    file: "build/commands/save.json";
    type: "json";
}

data-input refused {
    file: "build/commands/refuse.json";
    type: "json";
}

data-input retried {
    file: "build/commands/retry.json";
    type: "json";
}

data-input checked {
    file: "build/form-model.json";
    type: "json";
}

data-input derived {
    file: "build/commands/derived.yaml";
    type: "json";
}

data-input walked {
    file: "build/commands/walks.json";
    type: "json";
}

data-input grid320 {
    file: "build/commands/grid-320.json";
    type: "json";
}

data-input climb320 {
    file: "build/commands/path-320.json";
    type: "entaxis-ui-fitting/FitReport";
}

data-input grid360 {
    file: "build/commands/grid-360.json";
    type: "json";
}

data-input climb360 {
    file: "build/commands/path-360.json";
    type: "entaxis-ui-fitting/FitReport";
}

data-input grid385 {
    file: "build/commands/grid-385.json";
    type: "json";
}

data-input climb385 {
    file: "build/commands/path-385.json";
    type: "entaxis-ui-fitting/FitReport";
}

data-input page {
    file: "build/commands/page.html";
    type: "string";
}

data-input heading {
    file: "build/commands/page.json";
    type: "json";
}

data-input repaired {
    file: "build/commands/index.html";
    type: "string";
}

data-input colors {
    file: "build/commands/theme.css";
    type: "string";
}

data-input styled {
    file: "build/commands/styled.html";
    type: "string";
}
