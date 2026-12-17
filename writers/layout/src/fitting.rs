//! `entaxis-ui-fitting`: fit the tutorial overview's card grid using the same
//! frame rules as the page projections (0.6.x
//! `0-spec/entaxis-ui-fitting.spec`), and its system `Fit`: the bounded climb
//! behind the CLI's `hill-climb` (operation `search`) and the grid search
//! behind `optimize` (objective `compact`).
//!
//! Every Int stays an `i64`; a division is a float division, as in 0.6.x,
//! before `floor` or `ceil` makes it an integer again.

use crate::num;
use crate::opt::{CheckedInt, checked_int, failed_int};
use crate::page::{OptPageLayout, PageLayout, frame, page_frame, valid_layout};

/// Desired minimum width, inter-card gap and the number of cards in each grid.
#[derive(Clone, Debug, PartialEq)]
pub struct FitInput {
    pub min_card: i64,
    pub gap: i64,
    pub groups: Vec<i64>,
}

/// Two inclusive upper bounds and their measured cost and minimum multi-column
/// width.
#[derive(Clone, Debug, PartialEq)]
pub struct FitPoint {
    pub one_until: i64,
    pub two_until: i64,
    pub score: i64,
    pub min_width: i64,
    pub feasible: bool,
}

/// `List<FitPoint>?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptListOfFitPoint {
    pub present: bool,
    pub value: Vec<FitPoint>,
}

/// A reproducible search trace and a replacement layout when feasible.
#[derive(Clone, Debug, PartialEq)]
pub struct FitReport {
    pub min_card: i64,
    pub gap: i64,
    pub groups: Vec<i64>,
    pub trace: Vec<FitPoint>,
    pub best: FitPoint,
    pub layout: OptPageLayout,
}

/// The params of the system `Fit`.
#[derive(Clone, Debug, PartialEq)]
pub struct FitParams {
    pub min_card: i64,
    pub gap: i64,
    pub groups: Vec<i64>,
    pub one_until: i64,
    pub two_until: i64,
}

/// The measures of the system `Fit`.
#[derive(Clone, Debug, PartialEq)]
pub struct FitMeasures {
    pub rows: i64,
    pub min_width: i64,
    pub feasible: i64,
}

/// One candidate of the objective `compact`: its varied params, its value
/// (`measures.rows`), whether it meets `subject_to`, and its measures.
#[derive(Clone, Debug, PartialEq)]
pub struct FitCandidate {
    pub one_until: i64,
    pub two_until: i64,
    pub value: i64,
    pub feasible: bool,
    pub measures: FitMeasures,
}

/// `FitCandidate?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptFitCandidate {
    pub present: bool,
    pub value: FitCandidate,
}

/// The grid search of the objective `compact`: the number of candidates and
/// of feasible ones, the best feasible candidate (absent when none is), and
/// every candidate in grid order.
#[derive(Clone, Debug, PartialEq)]
pub struct FitOptimum {
    pub candidates: i64,
    pub feasible: i64,
    pub best: OptFitCandidate,
    pub rows: Vec<FitCandidate>,
}

/// `floor(a / b)` with a float division, for `b` other than 0.
fn floor_quotient(a: i64, b: i64) -> i64 {
    num::floor(a as f64 / b as f64) as i64
}

/// `ceil(a / b)` with a float division, for `b` other than 0.
fn ceil_quotient(a: i64, b: i64) -> i64 {
    num::ceil(a as f64 / b as f64) as i64
}

/// One, two and three equal columns using the portable page vocabulary.
pub fn eui_fit_grid(a: i64, b: i64, gap: i64) -> PageLayout {
    PageLayout {
        name: "tiles".to_string(),
        variants: vec![
            frame(a, vec![0], gap, 0, 0),
            frame(b, vec![0, 0], gap, 0, 0),
            frame(0, vec![0, 0, 0], gap, 0, 0),
        ],
    }
}

/// The overview has a bounded width. Its horizontal inset grows at 865 logical
/// pixels. Unknown when no variant of the grid admits the width; a variant
/// without tracks is 0.6.x's error `eui_fit_width(): division by zero`.
pub fn eui_fit_width(grid: &PageLayout, width: i64) -> CheckedInt {
    let overview = PageLayout {
        name: "overview".to_string(),
        variants: vec![
            frame(864, vec![0], 0, 1248, 20),
            frame(0, vec![0], 0, 1248, 32),
        ],
    };
    let host = page_frame(&overview, width);
    let row = page_frame(grid, width);
    if !row.present {
        return CheckedInt {
            error: String::new(),
            present: false,
            value: 0,
        };
    }
    let n = row.value.tracks.len() as i64;
    if n == 0 {
        return failed_int("eui_fit_width(): division by zero");
    }
    checked_int(floor_quotient(
        width.min(host.value.limit) - 2 * host.value.inset - (n - 1) * row.value.gap,
        n,
    ))
}

/// Each chapter group starts a fresh grid. Zero columns for a group is 0.6.x's
/// error `eui_fit_rows(): division by zero`.
pub fn eui_fit_rows(groups: &[i64], cols: i64) -> CheckedInt {
    let mut rows = 0;
    for n in groups {
        if cols == 0 {
            return failed_int("eui_fit_rows(): division by zero");
        }
        rows += ceil_quotient(*n, cols);
    }
    checked_int(rows)
}

/// The value of a result its caller's own inputs make known and valid.
fn known(r: &CheckedInt) -> i64 {
    if !r.error.is_empty() || !r.present {
        panic!("eui_fit_point(): the fitted grid has tracks for every width");
    }
    r.value
}

/// Sum the rows over all 1121 integer viewports from 320 to 1440, counting each
/// interval once. Each trial has a <= 864 < b. A track can shrink only at a
/// column or inset change. A single column always uses the available width and
/// is exempt from the multi-column minimum.
pub fn eui_fit_point(a: i64, b: i64, cfg: &FitInput) -> FitPoint {
    let grid = eui_fit_grid(a, b, cfg.gap);
    let w0 = known(&eui_fit_width(&grid, a + 1));
    let w1 = known(&eui_fit_width(&grid, 865));
    let w2 = known(&eui_fit_width(&grid, b + 1));
    let narrowest = w0.min(w1.min(w2));
    let mut rows = Vec::new();
    for v in &grid.variants {
        rows.push(known(&eui_fit_rows(&cfg.groups, v.tracks.len() as i64)));
    }
    let mut positive = true;
    for n in &cfg.groups {
        if *n <= 0 {
            positive = false;
        }
    }
    FitPoint {
        one_until: a,
        two_until: b,
        score: (a - 319) * rows[0] + (b - a) * rows[1] + (1440 - b) * rows[2],
        min_width: narrowest,
        feasible: valid_layout(&grid)
            && cfg.min_card > 0
            && narrowest >= cfg.min_card
            && !cfg.groups.is_empty()
            && positive,
    }
}

/// The published grid is the first choice. If necessary try the widest cards.
pub fn eui_fit_start(cfg: &FitInput) -> FitPoint {
    let base = eui_fit_point(864, 1216, cfg);
    if base.feasible {
        base
    } else {
        eui_fit_point(864, 1280, cfg)
    }
}

/// Evaluate just one neighbor, so a host can stop between two trials.
pub fn eui_fit_trial(p: &FitPoint, first: bool, cfg: &FitInput) -> FitPoint {
    if first {
        eui_fit_point((p.one_until - 64).max(544), p.two_until, cfg)
    } else {
        eui_fit_point(p.one_until, (p.two_until - 64).max(896), cfg)
    }
}

/// A tie keeps the earlier trial. Only feasible, strictly improving trials can
/// win.
pub fn eui_fit_winner(p: &FitPoint, trials: &[FitPoint]) -> FitPoint {
    let mut found = false;
    let mut winner = p.clone();
    for n in trials {
        if n.feasible && n.score < p.score && (!found || n.score < winner.score) {
            winner = n.clone();
            found = true;
        }
    }
    winner
}

/// A batch step compares the same two trials as an interactive round. Unknown
/// for an empty trace, which has no last point.
pub fn eui_fit_step(trace: &[FitPoint], cfg: &FitInput) -> OptListOfFitPoint {
    if trace.is_empty() {
        return OptListOfFitPoint {
            present: false,
            value: Vec::new(),
        };
    }
    let p = trace[trace.len() - 1].clone();
    let trials = vec![eui_fit_trial(&p, true, cfg), eui_fit_trial(&p, false, cfg)];
    let winner = eui_fit_winner(&p, &trials);
    let mut out = trace.to_vec();
    if winner != p {
        out.push(winner);
    }
    OptListOfFitPoint {
        present: true,
        value: out,
    }
}

/// Start at the published grid when feasible, otherwise at the widest possible
/// cards. A smaller breakpoint never adds rows. Five steps on the first axis
/// and six on the second exhaust the path.
pub fn eui_fit_climb(cfg: &FitInput) -> FitReport {
    let start = eui_fit_start(cfg);
    let mut path = vec![start.clone()];
    for i in 0..11 {
        if start.feasible && path.len() as i64 == i + 1 {
            path = eui_fit_step(&path, cfg).value;
        }
    }
    let best = path[path.len() - 1].clone();
    let layout = if best.feasible {
        OptPageLayout {
            present: true,
            value: eui_fit_grid(best.one_until, best.two_until, cfg.gap),
        }
    } else {
        OptPageLayout {
            present: false,
            value: PageLayout {
                name: String::new(),
                variants: Vec::new(),
            },
        }
    };
    FitReport {
        min_card: cfg.min_card,
        gap: cfg.gap,
        groups: cfg.groups.clone(),
        trace: path,
        best,
        layout,
    }
}

/// The default params of `Fit`.
pub fn fit_params() -> FitParams {
    FitParams {
        min_card: 320,
        gap: 16,
        groups: vec![2, 3, 2, 7],
        one_until: 864,
        two_until: 1216,
    }
}

/// `let cfg` of `Fit`.
pub fn fit_cfg(p: &FitParams) -> FitInput {
    FitInput {
        min_card: p.min_card,
        gap: p.gap,
        groups: p.groups.clone(),
    }
}

/// The measures of `Fit`: `rows`, `min_width` and `feasible` of `let point`.
pub fn fit_measures(p: &FitParams) -> FitMeasures {
    let point = eui_fit_point(p.one_until, p.two_until, &fit_cfg(p));
    FitMeasures {
        rows: point.score,
        min_width: point.min_width,
        feasible: if point.feasible { 1 } else { 0 },
    }
}

/// The operation `search` of `Fit`: the report it stores.
pub fn fit_search(p: &FitParams) -> FitReport {
    eui_fit_climb(&fit_cfg(p))
}

/// The objective `compact` of `Fit`: minimize `measures.rows` subject to
/// `measures.feasible == 1`, over `one_until` from 544 to 864 and `two_until`
/// from 896 to 1280, both by 64, the first key changing slowest. The best is
/// the first feasible candidate of least value in that order.
pub fn fit_compact(p: &FitParams) -> FitOptimum {
    let mut rows = Vec::new();
    let mut feasible = 0;
    let mut found = false;
    let mut best = 0;
    let mut best_value = 0;
    let mut one = 544;
    while one <= 864 {
        let mut two = 896;
        while two <= 1280 {
            let mut trial = p.clone();
            trial.one_until = one;
            trial.two_until = two;
            let measures = fit_measures(&trial);
            let candidate = FitCandidate {
                one_until: one,
                two_until: two,
                value: measures.rows,
                feasible: measures.feasible == 1,
                measures,
            };
            if candidate.feasible {
                feasible += 1;
                if !found || candidate.value < best_value {
                    best = rows.len() as i64;
                    best_value = candidate.value;
                    found = true;
                }
            }
            rows.push(candidate);
            two += 64;
        }
        one += 64;
    }
    let best = OptFitCandidate {
        present: found,
        value: if found {
            rows[best as usize].clone()
        } else {
            FitCandidate {
                one_until: 0,
                two_until: 0,
                value: 0,
                feasible: false,
                measures: FitMeasures {
                    rows: 0,
                    min_width: 0,
                    feasible: 0,
                },
            }
        },
    };
    FitOptimum {
        candidates: rows.len() as i64,
        feasible,
        best,
        rows,
    }
}
