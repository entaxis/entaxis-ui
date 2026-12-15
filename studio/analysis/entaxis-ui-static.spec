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

/// The same control positions must remain visible after applying the per-view execution bound.
fn pending_interactions(rows: List<Interaction>, limit: Int) -> List<Int> {
    pluck(slice(rows, min([len(rows), limit]), len(rows)), "site")
}

examples pending_interactions {
    case([{site: 63, kind: "tab"}, {site: 64, kind: "focus"}], 1) => [64];
    case([{site: 0, kind: "tab"}], 64) => [];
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
        pending_sites: List<Int> = [];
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
            pending_sites: pending_interactions(rows, state.limit),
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
            len(state.pending_sites) + len(state.steps) == state.planned;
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
