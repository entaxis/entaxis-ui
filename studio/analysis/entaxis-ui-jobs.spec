/// Local Studio job lifecycle and comparable measurements for IDE clients.
package entaxis-ui-jobs;
layer world;

/// One project and its latest checked run.
domain studio-jobs;

/// A client can request work for the inspected revision. Only a terminal run can be replayed. A
/// lost worker never causes a second submission automatically.
enum JobState { idle, queued, running, passed, failed, interrupted, stale, unavailable }

/// One keyboard walk at one viewport. Detailed traces stay in the local Studio.
struct WalkOutcome {
    passed: Bool,
    steps: Int,
    reach: Int?,
}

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
    clean_build: Int?,
    states: Int?,
    refused: Int?,
    submitted: Int?,
    accepted: Int?,
    walks: List<WalkOutcome>?,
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
    let walks = default(e.walks, []);
    let missing = any(walks, |w| w.reach == null || w.steps < 1);
    let blocked = len(filter(walks, |w| !w.passed || w.reach == null || w.steps < 1));
    let failures = if e.failed > 0 {
        e.failed
    } else if e.findings > 0 {
        e.findings
    } else {
        blocked
    };
    let ok = e.passed && !incomplete && failures == 0;
    let measured = if len(walks) == 0 {
        []
    } else {
        job_measure("Browser walks", len(walks), "count", "neutral")
            + job_measure("Walk steps", sum(pluck(walks, "steps")), "count", "neutral")
            + job_measure("Blocked walks", blocked, "count", "lower")
            + job_measure(
                "Maximum walk reach",
                if missing { null } else { max(pluck(walks, "reach")) },
                "px",
                "lower",
            )
    };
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
        failed: failures,
        unsupported: e.unsupported,
        pending: e.pending,
        detail: if incomplete { "Coverage incomplete" } else { "" },
        kpis: job_measure(label, e.checked, "checks", "higher")
            + job_measure("Maximum scroll", e.scroll, "px", "lower")
            + job_measure("Maximum body height", e.body, "px", "lower")
            + job_measure("Maximum load", e.load, "ms", "lower")
            + job_measure("Clean build", e.clean_build, "ms", "lower")
            + job_measure("Reachable states", e.states, "count", "neutral")
            + job_measure("Keyboard submissions", e.submitted, "count", "neutral")
            + job_measure("Refusal checks", e.refused, "count", "neutral")
            + job_measure("Accepted writes", e.accepted, "count", "neutral")
            + measured,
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
#[domain(studio-jobs)]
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
                    clean_build: 15,
                },
            },
        }
        step decide() expect {
            state.summary.status == "passed";
            len(state.summary.kpis) == 5;
            state.summary.kpis[4].direction == "lower";
            state.summary.kpis[1].value == 0;
        };
    }

    scenario walk-samples {
        given {
            params: {
                evidence: {
                    passed: true,
                    checked: 5,
                    failed: 0,
                    findings: 0,
                    pending: 0,
                    unsupported: 0,
                    states: 3,
                    walks: [
                        {passed: true, steps: 4, reach: 20},
                        {passed: true, steps: 2, reach: 0},
                    ],
                },
            },
        }
        step decide() expect {
            state.summary.status == "passed" && state.summary.checked == 5;
            pluck(state.summary.kpis, "value") == [5, 3, 2, 6, 0, 20];
            state.summary.kpis[5].direction == "lower";
        };
    }

    scenario missing-walk-reading {
        given {
            params: {
                evidence: {
                    passed: true,
                    checked: 5,
                    failed: 0,
                    findings: 0,
                    pending: 0,
                    unsupported: 0,
                    states: 3,
                    walks: [
                        {passed: true, steps: 4, reach: null},
                        {passed: true, steps: 2, reach: 0},
                    ],
                },
            },
        }
        step decide() expect {
            state.summary.status == "failed" && state.summary.failed == 1;
            pluck(state.summary.kpis, "value") == [5, 3, 2, 6, 1];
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
