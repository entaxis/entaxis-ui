/// Fit the tutorial overview's card grid using the same frame rules as the page projections.
package entaxis-ui-fitting;
use entaxis-ui;

/// Fit portable page layouts to application data.
domain layout;

/// Desired minimum width, inter-card gap and the number of cards in each grid.
struct FitInput {
    min_card: Int,
    gap: Int,
    groups: List<Int>,
}

/// Two inclusive upper bounds and their measured cost and minimum multi-column width.
struct FitPoint {
    one_until: Int,
    two_until: Int,
    score: Int,
    min_width: Int,
    feasible: Bool,
}

/// A reproducible search trace and a replacement layout when feasible.
struct FitReport {
    min_card: Int,
    gap: Int,
    groups: List<Int>,
    trace: List<FitPoint>,
    best: FitPoint,
    layout: entaxis-ui::PageLayout?,
}

/// One, two and three equal columns using the portable page vocabulary.
fn eui_fit_grid(a: Int, b: Int, gap: Int) -> entaxis-ui::PageLayout {
    {
        name: "tiles",
        variants: [
            frame(a, [0], gap, 0, 0),
            frame(b, [0, 0], gap, 0, 0),
            frame(0, [0, 0, 0], gap, 0, 0),
        ],
    }
}

/// The overview has a bounded width. Its horizontal inset grows at 865 logical pixels.
fn eui_fit_width(grid: entaxis-ui::PageLayout, width: Int) -> Int {
    let host = page_frame(
        {name: "overview", variants: [frame(864, [0], 0, 1248, 20), frame(0, [0], 0, 1248, 32)]},
        width,
    );
    let row = page_frame(grid, width);
    let n = len(row.tracks);
    floor((min(width, host.limit) - 2 * host.inset - (n - 1) * row.gap) / n)
}

/// Each chapter group starts a fresh grid.
fn eui_fit_rows(groups: List<Int>, cols: Int) -> Int {
    sum(map(groups, |n| ceil(n / cols)))
}

/// Sum the rows over all 1121 integer viewports from 320 to 1440, counting each interval once. Each
/// trial has a <= 864 < b. A track can shrink only at a column or inset change. A single column
/// always uses the available width and is exempt from the multi-column minimum.
fn eui_fit_point(a: Int, b: Int, cfg: FitInput) -> FitPoint {
    let grid = eui_fit_grid(a, b, cfg.gap);
    let widths = map([a + 1, 865, b + 1], |w| eui_fit_width(grid, w));
    let narrowest = min(widths[0], min(widths[1], widths[2]));
    let rows = map(grid.variants, |v| eui_fit_rows(cfg.groups, len(v.tracks)));
    {
        one_until: a,
        two_until: b,
        score: (a - 319) * rows[0] + (b - a) * rows[1] + (1440 - b) * rows[2],
        min_width: narrowest,
        feasible: valid_layout(grid) && cfg.min_card > 0 && narrowest >= cfg.min_card
            && len(cfg.groups) > 0
            && all(cfg.groups, |n| n > 0),
    }
}

/// The published grid is the first choice. If necessary try the widest cards.
fn eui_fit_start(cfg: FitInput) -> FitPoint {
    let base = eui_fit_point(864, 1216, cfg);
    if base.feasible { base } else { eui_fit_point(864, 1280, cfg) }
}

/// Evaluate just one neighbor, so a host can stop between two trials.
fn eui_fit_trial(p: FitPoint, first: Bool, cfg: FitInput) -> FitPoint {
    if first {
        eui_fit_point(max(544, p.one_until - 64), p.two_until, cfg)
    } else {
        eui_fit_point(p.one_until, max(896, p.two_until - 64), cfg)
    }
}

/// A tie keeps the earlier trial. Only feasible, strictly improving trials can win.
fn eui_fit_winner(p: FitPoint, trials: List<FitPoint>) -> FitPoint {
    let better = filter(trials, |n| n.feasible && n.score < p.score);
    if len(better) == 0 { p } else { sort_by(better, |n| n.score)[0] }
}

/// A batch step compares the same two trials as an interactive round.
fn eui_fit_step(trace: List<FitPoint>, cfg: FitInput) -> List<FitPoint> {
    let p = last(trace);
    let winner = eui_fit_winner(p, [eui_fit_trial(p, true, cfg), eui_fit_trial(p, false, cfg)]);
    if winner == p { trace } else { append(trace, winner) }
}

/// Start at the published grid when feasible, otherwise at the widest possible cards. A smaller
/// breakpoint never adds rows. Five steps on the first axis and six on the second exhaust the path.
fn eui_fit_climb(cfg: FitInput) -> FitReport {
    let start = eui_fit_start(cfg);
    let path = fold(
        range(11),
        [start],
        |xs, i| if start.feasible && len(xs) == i + 1 { eui_fit_step(xs, cfg) } else { xs },
    );
    let best = last(path);
    {
        min_card: cfg.min_card,
        gap: cfg.gap,
        groups: cfg.groups,
        trace: path,
        best: best,
        layout: if best.feasible {
            eui_fit_grid(best.one_until, best.two_until, cfg.gap)
        } else {
            null
        },
    }
}

/// Compare a complete grid search against a bounded deterministic climb.
#[domain(layout)]
system Fit {
    params {
        min_card: Int = 320;
        gap: Int = 16;
        groups: List<Int> = [2, 3, 2, 7];
        one_until: Int = 864;
        two_until: Int = 1216;
    }

    state {
        report: FitReport? = null;
    }

    let cfg = {min_card: params.min_card, gap: params.gap, groups: params.groups};
    let point = eui_fit_point(params.one_until, params.two_until, let.cfg);

    measure rows = let.point.score;

    measure min_width = let.point.min_width;

    measure feasible = if let.point.feasible { 1 } else { 0 };

    operation search() {
        update {
            report: eui_fit_climb(let.cfg),
        }
    }

    scenario trial {
        expect {
            measures.feasible == 0 || measures.rows >= 1121 * len(params.groups);
        }
    }

    scenario climb {
        step search();
        expect {
            state.report.best == last(state.report.trace);
            len(state.report.trace) <= 12;
            state.report.best.feasible == (state.report.layout != null);
        }
    }

    scenario tutorial {
        step search();
        expect {
            map(state.report.trace, |p| p.score) == [11790, 11406, 11022, 10894, 10766];
            state.report.layout == eui_fit_grid(736, 1088, 16);
            state.report.best.min_width == 331;
            state.report == eui_fit_climb(let.cfg);
        }
    }

    scenario wider {
        given { params: {min_card: 360} }
        step search();
        expect {
            state.report.best.score == 11406;
            state.report.best.one_until == 800 && state.report.best.two_until == 1216;
        }
    }

    scenario different-groups {
        given { params: {gap: 40, groups: [2, 2, 9]} }
        step search();
        expect {
            state.report.best.score == 9773;
            state.report.layout == eui_fit_grid(736, 1152, 40);
        }
    }

    scenario impossible {
        given { params: {min_card: 385} }
        step search();
        expect {
            !state.report.best.feasible && state.report.layout == null;
            len(state.report.trace) == 1;
        }
    }

    objective compact {
        scenario: "trial";
        minimize: measures.rows;
        subject_to: measures.feasible == 1;
        vary: {
            one_until: {min: 544, max: 864, step: 64},
            two_until: {min: 896, max: 1280, step: 64},
        };
    }
}
