//! `entaxis-ui-fitting`: fit the tutorial overview's card grid using the same
//! frame rules as the page projections (0.6.x
//! `0-spec/entaxis-ui-fitting.spec`), and its system `Fit`: the bounded climb
//! behind the CLI's `hill-climb` (operation `search`) and the grid search
//! behind `optimize` (objective `compact`).
//!
//! Every Int stays an `i64`; a division is a float division, as in 0.6.x,
//! before `floor` or `ceil` makes it an integer again. A step that would leave
//! 64 bits is refused (`int`, org decision P-L2): the function returns a
//! `Checked` record whose `error` names the function, the operation and its
//! operands, prefixed by each caller's name.

use crate::int;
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

/// A point or the error it is refused with (`error` empty for a point).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedFitPoint {
    pub error: String,
    pub value: FitPoint,
}

/// A trace, an unknown trace (`present` false), or the error it is refused
/// with (`error` empty otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedListOfFitPoint {
    pub error: String,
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

/// A report or the error it is refused with.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedFitReport {
    pub error: String,
    pub value: FitReport,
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

/// Measures or the error they are refused with.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedFitMeasures {
    pub error: String,
    pub value: FitMeasures,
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

/// A search or the error a candidate's run is refused with.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedFitOptimum {
    pub error: String,
    pub value: FitOptimum,
}

/// A point of zeros, the value beside an error.
fn zero_point() -> FitPoint {
    FitPoint {
        one_until: 0,
        two_until: 0,
        score: 0,
        min_width: 0,
        feasible: false,
    }
}

/// The point refused with `error`.
fn refused_point(error: &str) -> CheckedFitPoint {
    CheckedFitPoint {
        error: error.to_string(),
        value: zero_point(),
    }
}

/// An empty report, the value beside an error.
fn zero_report() -> FitReport {
    FitReport {
        min_card: 0,
        gap: 0,
        groups: Vec::new(),
        trace: Vec::new(),
        best: zero_point(),
        layout: OptPageLayout {
            present: false,
            value: PageLayout {
                name: String::new(),
                variants: Vec::new(),
            },
        },
    }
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
    let f = "eui_fit_width";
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
    let mut err = String::new();
    let inset = int::mul(&mut err, f, 2, host.value.inset);
    let inner = int::sub(&mut err, f, width.min(host.value.limit), inset);
    let gaps = int::sub(&mut err, f, n, 1);
    let gaps = int::mul(&mut err, f, gaps, row.value.gap);
    let span = int::sub(&mut err, f, inner, gaps);
    if !err.is_empty() {
        return failed_int(&err);
    }
    if n == 0 {
        return failed_int("eui_fit_width(): division by zero");
    }
    let q = int::floor_div(&mut err, f, span, n);
    if !err.is_empty() {
        return failed_int(&err);
    }
    checked_int(q)
}

/// Each chapter group starts a fresh grid. Zero columns for a group is 0.6.x's
/// error `eui_fit_rows(): division by zero`.
pub fn eui_fit_rows(groups: &[i64], cols: i64) -> CheckedInt {
    let f = "eui_fit_rows";
    let mut err = String::new();
    let mut quotients = Vec::new();
    for n in groups {
        if cols == 0 {
            return failed_int("eui_fit_rows(): division by zero");
        }
        quotients.push(int::ceil_div(&mut err, f, *n, cols));
        if !err.is_empty() {
            return failed_int(&err);
        }
    }
    let mut rows = 0;
    for q in &quotients {
        rows = int::add(&mut err, f, rows, *q);
    }
    if !err.is_empty() {
        return failed_int(&err);
    }
    checked_int(rows)
}

/// Sum the rows over all 1121 integer viewports from 320 to 1440, counting each
/// interval once. Each trial has a <= 864 < b. A track can shrink only at a
/// column or inset change. A single column always uses the available width and
/// is exempt from the multi-column minimum.
pub fn eui_fit_point(a: i64, b: i64, cfg: &FitInput) -> CheckedFitPoint {
    let f = "eui_fit_point";
    let mut err = String::new();
    let grid = eui_fit_grid(a, b, cfg.gap);
    let after_a = int::add(&mut err, f, a, 1);
    let after_b = int::add(&mut err, f, b, 1);
    if !err.is_empty() {
        return refused_point(&err);
    }
    let mut widths = Vec::new();
    for w in &vec![after_a, 865, after_b] {
        let r = eui_fit_width(&grid, *w);
        int::nested(&mut err, f, &r.error);
        if !err.is_empty() {
            return refused_point(&err);
        }
        widths.push(r.value);
    }
    let narrowest = widths[0].min(widths[1].min(widths[2]));
    let mut rows = Vec::new();
    for v in &grid.variants {
        let r = eui_fit_rows(&cfg.groups, v.tracks.len() as i64);
        int::nested(&mut err, f, &r.error);
        if !err.is_empty() {
            return refused_point(&err);
        }
        rows.push(r.value);
    }
    let one = int::sub(&mut err, f, a, 319);
    let one = int::mul(&mut err, f, one, rows[0]);
    let two = int::sub(&mut err, f, b, a);
    let two = int::mul(&mut err, f, two, rows[1]);
    let score = int::add(&mut err, f, one, two);
    let three = int::sub(&mut err, f, 1440, b);
    let three = int::mul(&mut err, f, three, rows[2]);
    let score = int::add(&mut err, f, score, three);
    if !err.is_empty() {
        return refused_point(&err);
    }
    let valid = valid_layout(&grid);
    int::nested(&mut err, f, &valid.error);
    if !err.is_empty() {
        return refused_point(&err);
    }
    let mut positive = true;
    for n in &cfg.groups {
        if *n <= 0 {
            positive = false;
        }
    }
    CheckedFitPoint {
        error: String::new(),
        value: FitPoint {
            one_until: a,
            two_until: b,
            score,
            min_width: narrowest,
            feasible: valid.value
                && cfg.min_card > 0
                && narrowest >= cfg.min_card
                && !cfg.groups.is_empty()
                && positive,
        },
    }
}

/// The published grid is the first choice. If necessary try the widest cards.
pub fn eui_fit_start(cfg: &FitInput) -> CheckedFitPoint {
    let base = eui_fit_point(864, 1216, cfg);
    if !base.error.is_empty() {
        return refused_point(&format!("eui_fit_start(): {}", base.error));
    }
    if base.value.feasible {
        return base;
    }
    let wide = eui_fit_point(864, 1280, cfg);
    if !wide.error.is_empty() {
        return refused_point(&format!("eui_fit_start(): {}", wide.error));
    }
    wide
}

/// Evaluate just one neighbor, so a host can stop between two trials.
pub fn eui_fit_trial(p: &FitPoint, first: bool, cfg: &FitInput) -> CheckedFitPoint {
    let f = "eui_fit_trial";
    let mut err = String::new();
    let r = if first {
        let a = int::sub(&mut err, f, p.one_until, 64);
        if !err.is_empty() {
            return refused_point(&err);
        }
        eui_fit_point(a.max(544), p.two_until, cfg)
    } else {
        let b = int::sub(&mut err, f, p.two_until, 64);
        if !err.is_empty() {
            return refused_point(&err);
        }
        eui_fit_point(p.one_until, b.max(896), cfg)
    };
    if !r.error.is_empty() {
        return refused_point(&format!("eui_fit_trial(): {}", r.error));
    }
    r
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
pub fn eui_fit_step(trace: &[FitPoint], cfg: &FitInput) -> CheckedListOfFitPoint {
    if trace.is_empty() {
        return CheckedListOfFitPoint {
            error: String::new(),
            present: false,
            value: Vec::new(),
        };
    }
    let p = trace[trace.len() - 1].clone();
    let mut trials = Vec::new();
    for first in &vec![true, false] {
        let t = eui_fit_trial(&p, *first, cfg);
        if !t.error.is_empty() {
            return CheckedListOfFitPoint {
                error: format!("eui_fit_step(): {}", t.error),
                present: false,
                value: Vec::new(),
            };
        }
        trials.push(t.value);
    }
    let winner = eui_fit_winner(&p, &trials);
    let mut out = trace.to_vec();
    if winner != p {
        out.push(winner);
    }
    CheckedListOfFitPoint {
        error: String::new(),
        present: true,
        value: out,
    }
}

/// Start at the published grid when feasible, otherwise at the widest possible
/// cards. A smaller breakpoint never adds rows. Five steps on the first axis
/// and six on the second exhaust the path.
pub fn eui_fit_climb(cfg: &FitInput) -> CheckedFitReport {
    let start = eui_fit_start(cfg);
    if !start.error.is_empty() {
        return CheckedFitReport {
            error: format!("eui_fit_climb(): {}", start.error),
            value: zero_report(),
        };
    }
    let start = start.value;
    let mut path = vec![start.clone()];
    for i in 0..11 {
        if start.feasible && path.len() as i64 == i + 1 {
            let step = eui_fit_step(&path, cfg);
            if !step.error.is_empty() {
                return CheckedFitReport {
                    error: format!("eui_fit_climb(): {}", step.error),
                    value: zero_report(),
                };
            }
            path = step.value;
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
    CheckedFitReport {
        error: String::new(),
        value: FitReport {
            min_card: cfg.min_card,
            gap: cfg.gap,
            groups: cfg.groups.clone(),
            trace: path,
            best,
            layout,
        },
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
pub fn fit_measures(p: &FitParams) -> CheckedFitMeasures {
    let point = eui_fit_point(p.one_until, p.two_until, &fit_cfg(p));
    if !point.error.is_empty() {
        return CheckedFitMeasures {
            error: format!("fit_measures(): {}", point.error),
            value: FitMeasures {
                rows: 0,
                min_width: 0,
                feasible: 0,
            },
        };
    }
    let point = point.value;
    CheckedFitMeasures {
        error: String::new(),
        value: FitMeasures {
            rows: point.score,
            min_width: point.min_width,
            feasible: if point.feasible { 1 } else { 0 },
        },
    }
}

/// The operation `search` of `Fit`: the report it stores.
pub fn fit_search(p: &FitParams) -> CheckedFitReport {
    let r = eui_fit_climb(&fit_cfg(p));
    if !r.error.is_empty() {
        return CheckedFitReport {
            error: format!("fit_search(): {}", r.error),
            value: zero_report(),
        };
    }
    r
}

/// The objective `compact` of `Fit`: minimize `measures.rows` subject to
/// `measures.feasible == 1`, over `one_until` from 544 to 864 and `two_until`
/// from 896 to 1280, both by 64, the first key changing slowest. The best is
/// the first feasible candidate of least value in that order. A candidate
/// whose run is refused refuses the search.
pub fn fit_compact(p: &FitParams) -> CheckedFitOptimum {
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
            let measured = fit_measures(&trial);
            if !measured.error.is_empty() {
                return CheckedFitOptimum {
                    error: format!("fit_compact(): {}", measured.error),
                    value: FitOptimum {
                        candidates: 0,
                        feasible: 0,
                        best: no_candidate(),
                        rows: Vec::new(),
                    },
                };
            }
            let measures = measured.value;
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
    let best = if found {
        OptFitCandidate {
            present: true,
            value: rows[best as usize].clone(),
        }
    } else {
        no_candidate()
    };
    CheckedFitOptimum {
        error: String::new(),
        value: FitOptimum {
            candidates: rows.len() as i64,
            feasible,
            best,
            rows,
        },
    }
}

/// No candidate.
fn no_candidate() -> OptFitCandidate {
    OptFitCandidate {
        present: false,
        value: FitCandidate {
            one_until: 0,
            two_until: 0,
            value: 0,
            feasible: false,
            measures: FitMeasures {
                rows: 0,
                min_width: 0,
                feasible: 0,
            },
        },
    }
}
