/// One inspected component can own many distinct labels or scroll regions.
package entaxis-ui-static;
layer world;

/// State-dependent observations in a published site.
domain static-review;

/// One available interaction site. Only the ordinal crosses the observation boundary.
struct Control {
    site: Int,
    role: String,
    local: Bool,
    bound: Bool,
}

/// One keyboard gesture from a fresh arrival. Unsupported controls are coverage gaps.
enum Gesture { tab, disclosure, focus, fragment, choice, choose, spin, edit, play, advance, restart,
    refresh, reset, download, unsupported }

/// The browser resolves the ordinal again on the same document structure.
struct Interaction {
    site: Int,
    kind: Gesture,
}

/// One full review, aggregated over every requested page and viewport.
struct Coverage {
    planned: Int,
    checked: Int,
    failed: Int,
    actionable: Int,
    regressions: Int,
    unverified: Int?,
}

/// One page at one size. Timing is sampled separately and never used as a single-run threshold.
struct Replay {
    before: Int,
    after: Int,
    scroll_before: Int,
    scroll_after: Int,
}

/// A finding is actionable until every contributing leaf has independent evidence.
struct Evidence {
    measure: String,
    value: Int,
    leaves: Int,
    revealed: Int,
    scrolled: Int,
}

/// A client can request work for the inspected revision. Only a terminal run can be replayed. A
/// lost worker never causes a second submission automatically.
enum JobState { idle, queued, running, passed, failed, interrupted, stale, unavailable }

/// Aggregates only. A refusal is an expected result when its independent readback is unchanged.
struct JobEvidence {
    passed: Bool,
    checked: Int,
    failed: Int,
    findings: Int,
    pending: Int,
    unsupported: Int,
    scroll: Int?,
    body: Int?,
    load: Int?,
    states: Int?,
    refused: Int?,
    submitted: Int?,
    accepted: Int?,
}

/// Only matching units and directions are comparable across runs.
struct JobMetric {
    name: String,
    value: Int,
    unit: String,
    direction: String,
}

/// A terminal receipt for a verified project revision.
struct JobSummary {
    status: JobState,
    checked: Int,
    failed: Int,
    unsupported: Int,
    pending: Int,
    kpis: List<JobMetric>,
    detail: String,
}

/// A width that gets worse disqualifies its page from the next combination.
fn preserved(r: Replay) -> Bool {
    r.after > 0 && r.after <= r.before && r.scroll_after >= 0 && r.scroll_after <= r.scroll_before
}

/// Spacing proposals must improve real pages without shifting the cost to another viewport.
fn improves_layout(rows: List<Replay>) -> Bool {
    all(rows, |r| preserved(r)) && any(
        rows,
        |r| r.after < r.before || r.scroll_after < r.scroll_before,
    )
}

examples improves_layout {
    case([]) => false;
    case([{before: 40, after: 40, scroll_before: 0, scroll_after: 0}]) => false;
    case([{before: 40, after: 39, scroll_before: 0, scroll_after: 1}]) => false;
    case([{before: 40, after: 39, scroll_before: 0, scroll_after: 0}]) => true;
}

/// Missing witnesses, failed steps and unproved findings all block a proposal.
fn review_satisfied(c: Coverage) -> Bool {
    c.checked >= 0 && c.checked == c.planned && c.failed == 0 && c.actionable == 0
        && c.regressions == 0
        && default(c.unverified, 0) == 0
}

examples review_satisfied {
    case({planned: 65, checked: 64, failed: 0, actionable: 0, regressions: 0}) => false;
    case({planned: 5, checked: 5, failed: 1, actionable: 0, regressions: 0}) => false;
    case({planned: 5, checked: 5, failed: 0, actionable: 1, regressions: 0}) => false;
    case({planned: 5, checked: 5, failed: 0, actionable: 0, regressions: 1}) => false;
    case(
        {planned: 5, checked: 5, failed: 0, actionable: 0, regressions: 0, unverified: 1},
    ) => false;
    case({planned: 5, checked: 5, failed: 0, actionable: 0, regressions: 0}) => true;
}

/// An action needs a local, unambiguous target and a known read-only interaction.
fn gesture(site: Control) -> Gesture {
    if site.site < 0 || !site.local || !site.bound {
        "unsupported"
    } else {
        let gestures = {
            tab: "tab",
            "radio-tab": "tab",
            summary: "disclosure",
            "controlled-summary": "disclosure",
            expand: "disclosure",
            tooltip: "focus",
            anchor: "fragment",
            "radio-choice": "choice",
            "select-one": "choose",
            number: "spin",
            textarea: "edit",
            "local-play": "play",
            "local-advance": "advance",
            "local-restart": "restart",
            "local-refresh": "refresh",
            "local-reset": "reset",
            "local-download": "download",
        };
        default(gestures[site.role], "unsupported")
    }
}

examples gesture {
    case({site: 1, role: "tab", local: false, bound: true}) => "unsupported";
    case({site: 2, role: "tab", local: true, bound: true}) => "tab";
    case({site: 3, role: "expand", local: true, bound: false}) => "unsupported";
    case({site: 4, role: "expand", local: true, bound: true}) => "disclosure";
    case({site: 5, role: "tooltip", local: true, bound: true}) => "focus";
    case({site: 6, role: "anchor", local: true, bound: true}) => "fragment";
    case({site: 7, role: "submit", local: true, bound: true}) => "unsupported";
    case({site: 8, role: "controlled-summary", local: true, bound: true}) => "disclosure";
    case({site: 9, role: "radio-tab", local: true, bound: true}) => "tab";
    case({site: 10, role: "radio-tab", local: true, bound: false}) => "unsupported";
    case({site: 11, role: "radio-choice", local: true, bound: true}) => "choice";
    case({site: 12, role: "textarea", local: true, bound: false}) => "unsupported";
    case({site: 13, role: "local-download", local: true, bound: true}) => "download";
    case({site: 14, role: "local-download", local: false, bound: true}) => "unsupported";
    case({site: 15, role: "local-submit", local: true, bound: true}) => "unsupported";
}

/// Deterministic document order. Count every supported site before applying the limit.
fn interactions(sites: List<Control>) -> List<Interaction> {
    let rows = map(sites, |s| {site: s.site, kind: gesture(s)});
    filter(rows, |r| r.kind != "unsupported")
}

/// Keyboard evidence can explain horizontal scrolling but never clipping or occlusion.
fn classify(row: Evidence) -> String {
    if row.measure == "hidden" && row.leaves > 0 && row.value == row.leaves
        && row.revealed == row.leaves
        && row.scrolled == 0 {
        "inactive"
    } else if row.measure == "overflow" && row.value > 1 && row.leaves > 0
        && row.scrolled == row.leaves
        && row.revealed == 0 {
        "scroll"
    } else {
        "actionable"
    }
}

examples classify {
    case({measure: "hidden", value: 2, leaves: 2, revealed: 1, scrolled: 0}) => "actionable";
    case({measure: "hidden", value: 2, leaves: 2, revealed: 2, scrolled: 0}) => "inactive";
    case({measure: "overflow", value: 9, leaves: 2, revealed: 0, scrolled: 1}) => "actionable";
    case({measure: "overflow", value: 9, leaves: 2, revealed: 0, scrolled: 2}) => "scroll";
    case({measure: "clipped", value: 1, leaves: 1, revealed: 1, scrolled: 0}) => "actionable";
    case({measure: "object_text", value: 2, leaves: 1, revealed: 1, scrolled: 1}) => "actionable";
    case({measure: "occluded", value: 1, leaves: 1, revealed: 1, scrolled: 0}) => "actionable";
}

/// Missing measurements stay absent. A measured zero must be retained for comparisons.
fn job_measure(name: String, value: Int?, unit: String, direction: String) -> List<JobMetric> {
    if value == null {
        []
    } else {
        [{name: name, value: value, unit: unit, direction: direction}]
    }
}

examples job_measure {
    case("Load", null, "ms", "lower") => [];
    case(
        "Scroll",
        0,
        "px",
        "lower",
    ) => [{name: "Scroll", value: 0, unit: "px", direction: "lower"}];
}

/// A complete keyboard run is independent of model size. Incomplete evidence blocks a pass.
fn job_summary(e: JobEvidence) -> JobSummary {
    let incomplete = e.pending != 0 || e.unsupported != 0;
    let ok = e.passed && !incomplete && e.failed == 0 && e.findings == 0;
    let label = if e.submitted != null {
        "Component checks"
    } else if e.states != null {
        "Keyboard paths across viewports"
    } else {
        "Keyboard checks"
    };
    {
        status: if ok { "passed" } else { "failed" },
        checked: e.checked,
        failed: if e.failed == 0 { e.findings } else { e.failed },
        unsupported: e.unsupported,
        pending: e.pending,
        detail: if incomplete { "Coverage incomplete" } else { "" },
        kpis: job_measure(label, e.checked, "checks", "higher")
            + job_measure("Maximum scroll", e.scroll, "px", "lower")
            + job_measure("Maximum body height", e.body, "px", "lower")
            + job_measure("Maximum load", e.load, "ms", "lower")
            + job_measure("Reachable states", e.states, "count", "neutral")
            + job_measure("Keyboard submissions", e.submitted, "count", "neutral")
            + job_measure("Refusal checks", e.refused, "count", "neutral")
            + job_measure("Accepted writes", e.accepted, "count", "neutral"),
    }
}

/// Decide before claiming a job. Inspection and status never start a worker.
fn job_decision(action: String, previous: JobState, current: Bool, alive: Bool,
    matches: Bool) -> JobState {
    let active = contains(["queued", "running"], previous);
    let status = if !current {
        "stale"
    } else if active && !alive {
        "interrupted"
    } else {
        previous
    };
    if action == "inspect" && (!current || previous == "stale") && !alive {
        "idle"
    } else if contains(["inspect", "status"], action) {
        status
    } else if !matches || !current && (action == "replay" || alive) {
        "stale"
    } else if active && alive {
        previous
    } else if action == "run"
        || action == "replay" && contains(["passed", "failed", "interrupted"], status) {
        "queued"
    } else {
        "unavailable"
    }
}

examples job_decision {
    case("inspect", "idle", true, false, true) => "idle";
    case("status", "running", true, false, true) => "interrupted";
    case("inspect", "passed", false, false, true) => "idle";
    case("inspect", "running", false, true, true) => "stale";
    case("status", "passed", false, false, true) => "stale";
    case("run", "idle", true, false, true) => "queued";
    case("run", "running", true, true, true) => "running";
    case("run", "passed", false, false, true) => "queued";
    case("run", "failed", true, false, false) => "stale";
    case("replay", "idle", true, false, true) => "unavailable";
    case("replay", "passed", false, false, true) => "stale";
    case("replay", "failed", true, false, true) => "queued";
    case("replay", "queued", true, false, true) => "queued";
}

/// The workspace host supplies facts about the last local run. A worker receives no URL,
/// credential, source path or shell command from a client.
#[domain(static-review)]
system LocalJob {
    params {
        action: String = "inspect";
        previous: JobState = "idle";
        current: Bool = true;
        alive: Bool = false;
        matches: Bool = true;
        evidence: JobEvidence? = null;
    }

    state {
        status: JobState = "idle";
        start: Bool = false;
        summary: JobSummary? = null;
    }

    operation decide(action: String?, previous: JobState?, current: Bool?, alive: Bool?,
        matches: Bool?) {
        let intent = default(action, params.action);
        let busy = default(alive, params.alive);
        let next_status = job_decision(
            intent,
            default(previous, params.previous),
            default(current, params.current),
            busy,
            default(matches, params.matches),
        );
        update {
            status: next_status,
            summary: if params.evidence == null { null } else { job_summary(params.evidence) },
            start: next_status == "queued" && !busy && contains(["run", "replay"], intent),
        }
    }

    scenario request {
        step decide();
        expect {
            !state.start || params.matches && !params.alive;
            !state.start || params.action == "run" || params.action == "replay" && params.current;
        }
    }

    scenario duplicate {
        given { params: {action: "run", previous: "queued", alive: true} }
        step decide() expect { state.status == "queued" && !state.start; };
    }

    scenario retry {
        given { params: {action: "replay", previous: "failed"} }
        step decide() expect { state.status == "queued" && state.start; };
    }

    scenario incomplete {
        given {
            params: {
                evidence: {
                    passed: true,
                    checked: 4,
                    failed: 0,
                    findings: 0,
                    pending: 1,
                    unsupported: 0,
                    states: 18,
                    submitted: 3,
                    refused: 2,
                    accepted: 1,
                },
            },
        }
        step decide() expect {
            state.summary.status == "failed";
            state.summary.pending == 1;
            len(state.summary.kpis) == 5;
        };
    }

    scenario measured {
        given {
            params: {
                evidence: {
                    passed: true,
                    checked: 4,
                    failed: 0,
                    findings: 0,
                    pending: 0,
                    unsupported: 0,
                    scroll: 0,
                    body: 500,
                    load: 7,
                },
            },
        }
        step decide() expect {
            state.summary.status == "passed";
            len(state.summary.kpis) == 4;
            state.summary.kpis[1].value == 0;
        };
    }

    explore {
        depth: 1;
        inputs: {
            decide: [
                {},
                {action: "run"},
                {action: "run", previous: "queued", alive: true},
                {action: "run", previous: "running", alive: true},
                {action: "status", previous: "running"},
                {action: "status", previous: "passed"},
                {action: "status", previous: "failed"},
                {action: "status", previous: "passed", current: false},
                {action: "replay"},
                {action: "replay", previous: "failed"},
                {action: "replay", previous: "passed", matches: false},
            ],
        };
    }
}

/// A fresh browser capture is the only source of evidence. A review does not modify the site.
#[domain(static-review)]
system Review {
    params {
        evidence: List<Evidence> = [];
        controls: List<Control> = [];
        replay: List<Replay>? = null;
        coverage: Coverage = {planned: 0, checked: 0, failed: 0, actionable: 0, regressions: 0};
    }

    state {
        losses: List<Bool> = [];
        dispositions: List<String> = [];
        steps: List<Interaction> = [];
        unsupported_sites: List<Int> = [];
        planned: Int = 0;
        unsupported: Int = 0;
        limit: Int = 64;
        passed: Bool = false;
    }

    operation discover() {
        let rows = interactions(params.controls);
        let gaps = filter(params.controls, |s| gesture(s) == "unsupported");
        update {
            steps: slice(rows, 0, min([len(rows), state.limit])),
            planned: len(rows),
            unsupported: len(gaps),
            unsupported_sites: pluck(gaps, "site"),
        }
    }

    operation inspect() {
        update {
            dispositions: map(params.evidence, |row| classify(row)),
        }
    }

    operation decide() {
        update {
            losses: map(default(params.replay, []), |row| !preserved(row)),
            passed: review_satisfied(params.coverage)
                && (params.replay == null
                    || params.coverage.unverified == 0 && improves_layout(params.replay)),
        }
    }

    scenario verdict {
        step decide();
        expect {
            state.passed
                == (review_satisfied(params.coverage)
                    && (params.replay == null
                        || params.coverage.unverified == 0 && improves_layout(params.replay)));
        }
    }

    scenario truncated {
        given {
            params: {
                coverage: {planned: 65, checked: 64, failed: 0, actionable: 0, regressions: 0},
            },
        }
        step decide();
        expect {
            !state.passed;
        }
    }

    scenario affected-gap {
        given {
            params: {
                coverage: {
                    planned: 2,
                    checked: 2,
                    failed: 0,
                    actionable: 0,
                    regressions: 0,
                    unverified: 1,
                },
            },
        }
        step decide();
        expect {
            !state.passed;
        }
    }

    scenario missing-impact {
        given { params: {replay: [{before: 800, after: 700, scroll_before: 40, scroll_after: 0}]} }
        step decide();
        expect {
            !state.passed;
        }
    }

    scenario shifted-cost {
        given {
            params: {
                coverage: {
                    planned: 1,
                    checked: 1,
                    failed: 0,
                    actionable: 0,
                    regressions: 0,
                    unverified: 0,
                },
                replay: [
                    {before: 800, after: 700, scroll_before: 40, scroll_after: 0},
                    {before: 600, after: 610, scroll_before: 0, scroll_after: 0},
                ],
            },
        }
        step decide();
        expect {
            !state.passed;
            state.losses == [false, true];
        }
    }

    scenario run {
        step inspect();
        expect {
            len(state.dispositions) == len(params.evidence);
        }
    }

    scenario derive {
        step discover();
        expect {
            state.planned + state.unsupported == len(params.controls);
            len(state.unsupported_sites) == state.unsupported;
            len(state.steps) == min([state.limit, state.planned]);
        }
    }

    scenario supported {
        given {
            params: {
                controls: [
                    {site: 1, role: "summary", local: true, bound: true},
                    {site: 2, role: "tab", local: false, bound: true},
                    {site: 6, role: "anchor", local: true, bound: true},
                ],
            },
        }
        step discover();
        expect {
            state.steps == [{site: 1, kind: "disclosure"}, {site: 6, kind: "fragment"}];
            state.unsupported == 1;
            state.unsupported_sites == [2];
            state.planned == 2;
        }
    }

    scenario responsive {
        given {
            params: {
                controls: [
                    {site: 4, role: "controlled-summary", local: true, bound: true},
                    {site: 9, role: "radio-tab", local: true, bound: true},
                    {site: 12, role: "radio-tab", local: true, bound: false},
                    {site: 14, role: "other", local: false, bound: false},
                ],
            },
        }
        step discover();
        expect {
            state.steps == [{site: 4, kind: "disclosure"}, {site: 9, kind: "tab"}];
            state.unsupported_sites == [12, 14];
            state.unsupported == 2 && state.planned == 2;
        }
    }

    /// Only known local bindings are eligible. Keep the original site numbers across gaps.
    scenario local-controls {
        given {
            params: {
                controls: [
                    {site: 1, role: "radio-choice", local: true, bound: true},
                    {site: 2, role: "select-one", local: true, bound: true},
                    {site: 3, role: "number", local: true, bound: true},
                    {site: 4, role: "textarea", local: true, bound: true},
                    {site: 5, role: "other", local: true, bound: true},
                    {site: 6, role: "local-play", local: true, bound: true},
                    {site: 7, role: "local-advance", local: true, bound: true},
                    {site: 8, role: "local-restart", local: true, bound: true},
                    {site: 9, role: "local-refresh", local: true, bound: true},
                    {site: 10, role: "local-reset", local: true, bound: true},
                    {site: 11, role: "local-download", local: true, bound: true},
                    {site: 12, role: "local-download", local: false, bound: true},
                    {site: 13, role: "select-one", local: true, bound: false},
                ],
            },
        }
        step discover();
        expect {
            state.planned == 10 && state.unsupported == 3;
            state.unsupported_sites == [5, 12, 13];
            pluck(state.steps, "site") == [1, 2, 3, 4, 6, 7, 8, 9, 10, 11];
            pluck(state.steps, "kind") == [
                "choice",
                "choose",
                "spin",
                "edit",
                "play",
                "advance",
                "restart",
                "refresh",
                "reset",
                "download",
            ];
            all(
                params.controls,
                |c| gesture(put(c, "local", false)) == "unsupported"
                    && gesture(put(c, "bound", false)) == "unsupported"
                    && gesture(put(c, "site", -1)) == "unsupported",
            );
        }
    }

    scenario partial {
        given {
            params: {
                evidence: [
                    {measure: "hidden", value: 2, leaves: 2, revealed: 1, scrolled: 0},
                    {measure: "overflow", value: 4, leaves: 1, revealed: 0, scrolled: 1},
                ],
            },
        }
        step inspect();
        expect {
            state.dispositions == ["actionable", "scroll"];
        }
    }
}
