/// A live driver for the tutorial grid. A transition evaluates at most one neighbor. The browser
/// controls the clock. All search decisions belong to the fitting model.
package entaxis-ui-climb;
use entaxis-ui, entaxis-ui-fitting;

/// One evaluation or decision per simulation.
domain live-grid;

/// Preserve the starting point for the final comparison alongside the current round.
struct Round {
    phase: String,
    initial: entaxis-ui-fitting::FitPoint,
    kept: entaxis-ui-fitting::FitPoint,
    trials: List<entaxis-ui-fitting::FitPoint>,
    turn: Int,
}

/// The column counts refer to the first viewport where a proposed change takes effect.
struct Comparison {
    width: Int,
    before: Int,
    after: Int,
    rows_before: Int,
    rows_after: Int,
}

/// The previous point, the point to draw and the state to carry into the next call.
struct Observation {
    cursor: Round,
    previous: entaxis-ui-fitting::FitPoint,
    focus: entaxis-ui-fitting::FitPoint,
    view: Comparison,
    groups: List<Int>,
}

/// Apply the normal page frame rule at the same width on both sides.
fn live_columns(p: entaxis-ui-fitting::FitPoint, width: Int, gap: Int) -> Int {
    len(page_frame(eui_fit_grid(p.one_until, p.two_until, gap), width).tracks)
}

/// Show the affected breakpoint or a representative two-column width before the first move.
fn live_view(p: entaxis-ui-fitting::FitPoint, q: entaxis-ui-fitting::FitPoint,
    cfg: entaxis-ui-fitting::FitInput) -> Comparison {
    let width = if p.one_until != q.one_until {
        q.one_until + 1
    } else if p.two_until != q.two_until {
        q.two_until + 1
    } else {
        p.one_until + 1
    };
    let a = live_columns(p, width, cfg.gap);
    let b = live_columns(q, width, cfg.gap);
    {
        width: width,
        before: a,
        after: b,
        rows_before: eui_fit_rows(cfg.groups, a),
        rows_after: eui_fit_rows(cfg.groups, b),
    }
}

/// Start at the published grid or its wider fallback. Each trial evaluates one neighbor. A decision
/// only uses already observed points.
fn live_next(last_round: Round?, cfg: entaxis-ui-fitting::FitInput) -> Round {
    if last_round == null {
        let start = eui_fit_start(cfg);
        {
            phase: if start.feasible { "start" } else { "impossible" },
            initial: start,
            kept: start,
            trials: [],
            turn: 0,
        }
    } else if contains(["done", "impossible"], last_round.phase) {
        last_round
    } else if len(last_round.trials) < 2 {
        let first = len(last_round.trials) == 0;
        let trial = eui_fit_trial(last_round.kept, first, cfg);
        {
            phase: if first { "first" } else { "second" },
            initial: last_round.initial,
            kept: last_round.kept,
            trials: last_round.trials + [trial],
            turn: last_round.turn + 1,
        }
    } else {
        let best = eui_fit_winner(last_round.kept, last_round.trials);
        {
            phase: if best == last_round.kept { "done" } else { "keep" },
            initial: last_round.initial,
            kept: best,
            trials: [],
            turn: last_round.turn + 1,
        }
    }
}

/// Derive the whole visible state from this single transition.
fn live_observe(prior: Round?, cfg: entaxis-ui-fitting::FitInput) -> Observation {
    let next = live_next(prior, cfg);
    let before = if prior == null {
        next.kept
    } else if next.phase == "done" {
        next.initial
    } else {
        prior.kept
    };
    let focus = if len(next.trials) == 0 { next.kept } else { last(next.trials) };
    {
        cursor: next,
        previous: before,
        focus: focus,
        view: live_view(before, focus, cfg),
        groups: cfg.groups,
    }
}

/// The host invokes exactly one transition for a step or clock tick.
#[domain(live-grid)]
system Watch {
    params {
        min_card: Int = 320;
        gap: Int = 16;
        prior: Round? = null;
    }

    state {
        frame: Observation? = null;
    }

    operation advance() {
        let cfg = {min_card: params.min_card, gap: params.gap, groups: [2, 3, 2, 7]};
        require params.min_card > 0 && params.gap >= 0 else invalid-size;
        update {
            frame: live_observe(params.prior, cfg),
        }
    }

    scenario tick {
        step advance();
        expect {
            state.frame != null;
            len(state.frame.cursor.trials) <= 2;
            state.frame.cursor.kept.feasible || state.frame.cursor.phase == "impossible";
        }
    }
}
