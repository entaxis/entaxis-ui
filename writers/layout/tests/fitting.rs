//! The system `Fit` of `entaxis-ui-fitting` (0.6.x
//! `0-spec/entaxis-ui-fitting.spec`): its six scenarios, each test named after
//! one, and its objective `compact`, the grid search behind the CLI's
//! `optimize`, as `ui-results/Commands` checks it (0.6.x `ui-results.spec`,
//! scenario `layouts`, function `optimum`) at the three widths the CLI runs.
//! The best candidates and feasible counts are those of `optimize
//! entaxis-ui-fitting/Fit compact --param min_card=<w>` with the pinned
//! Entaxis 0.7.3 release.

use ui_layout::fitting::{
    FitInput, FitMeasures, FitOptimum, FitParams, FitReport, eui_fit_grid, fit_cfg, fit_params,
};
use ui_layout::page::PageLayout;

/// The values below, each checked to come without an error.
fn fit_search(p: &FitParams) -> FitReport {
    let r = ui_layout::fitting::fit_search(p);
    assert_eq!(r.error, "");
    r.value
}

fn fit_measures(p: &FitParams) -> FitMeasures {
    let r = ui_layout::fitting::fit_measures(p);
    assert_eq!(r.error, "");
    r.value
}

fn fit_compact(p: &FitParams) -> FitOptimum {
    let r = ui_layout::fitting::fit_compact(p);
    assert_eq!(r.error, "");
    r.value
}

fn eui_fit_climb(cfg: &FitInput) -> FitReport {
    let r = ui_layout::fitting::eui_fit_climb(cfg);
    assert_eq!(r.error, "");
    r.value
}

fn valid_layout(rule: &PageLayout) -> bool {
    let r = ui_layout::page::valid_layout(rule);
    assert_eq!(r.error, "");
    r.value
}

fn scores(report: &FitReport) -> Vec<i64> {
    report.trace.iter().map(|p| p.score).collect()
}

#[test]
fn fit_trial() {
    let p = fit_params();
    let m = fit_measures(&p);
    assert!(m.feasible == 0 || m.rows >= 1121 * p.groups.len() as i64);
}

#[test]
fn fit_climb() {
    let report = fit_search(&fit_params());
    assert_eq!(report.best, report.trace[report.trace.len() - 1]);
    assert!(report.trace.len() <= 12);
    assert_eq!(report.best.feasible, report.layout.present);
}

#[test]
fn fit_tutorial() {
    let p = fit_params();
    let report = fit_search(&p);
    assert_eq!(scores(&report), [11790, 11406, 11022, 10894, 10766]);
    assert!(report.layout.present);
    assert_eq!(report.layout.value, eui_fit_grid(736, 1088, 16));
    assert_eq!(report.best.min_width, 331);
    assert_eq!(report, eui_fit_climb(&fit_cfg(&p)));
}

#[test]
fn fit_wider() {
    let p = FitParams {
        min_card: 360,
        ..fit_params()
    };
    let report = fit_search(&p);
    assert_eq!(report.best.score, 11406);
    assert_eq!(report.best.one_until, 800);
    assert_eq!(report.best.two_until, 1216);
}

#[test]
fn fit_different_groups() {
    let p = FitParams {
        gap: 40,
        groups: vec![2, 2, 9],
        ..fit_params()
    };
    let report = fit_search(&p);
    assert_eq!(report.best.score, 9773);
    assert!(report.layout.present);
    assert_eq!(report.layout.value, eui_fit_grid(736, 1152, 40));
}

#[test]
fn fit_impossible() {
    let p = FitParams {
        min_card: 385,
        ..fit_params()
    };
    let report = fit_search(&p);
    assert!(!report.best.feasible && !report.layout.present);
    assert_eq!(report.trace.len(), 1);
}

/// Scores that strictly decrease (0.6.x `ui-results.spec`, `improving`).
fn improving(scores: &[i64]) -> bool {
    !scores.is_empty() && scores.windows(2).all(|w| w[0] > w[1])
}

/// The grid search and the climb at one width, as `optimum` checks the CLI's
/// two reports; `expected` 0 means that no layout is feasible.
fn optimum(width: i64, expected: i64) {
    let p = FitParams {
        min_card: width,
        ..fit_params()
    };
    let grid = fit_compact(&p);
    let path = fit_search(&p);
    let report = eui_fit_climb(&fit_cfg(&p));
    assert_eq!(grid.candidates, 42);
    assert_eq!(report, path);
    assert!(improving(&scores(&path)));
    if expected == 0 {
        assert_eq!(grid.feasible, 0);
        assert!(!grid.best.present);
        assert!(!path.best.feasible && !path.layout.present);
    } else {
        assert!(grid.feasible > 0);
        assert!(grid.best.present);
        assert_eq!(grid.best.value.value, expected);
        assert_eq!(path.best.score, expected);
        assert!(path.best.feasible);
        assert!(path.layout.present);
        assert_eq!(path.layout.value.name, "tiles");
    }
}

#[test]
fn commands_layouts_320() {
    optimum(320, 10766);
    let grid = fit_compact(&FitParams {
        min_card: 320,
        ..fit_params()
    });
    assert_eq!(grid.feasible, 12);
    assert_eq!(
        (grid.best.value.one_until, grid.best.value.two_until),
        (736, 1088)
    );
    assert_eq!(grid.best.value.measures.min_width, 331);
}

#[test]
fn commands_layouts_360() {
    optimum(360, 11406);
    let grid = fit_compact(&FitParams {
        min_card: 360,
        ..fit_params()
    });
    assert_eq!(grid.feasible, 4);
    assert_eq!(
        (grid.best.value.one_until, grid.best.value.two_until),
        (800, 1216)
    );
    assert_eq!(grid.best.value.measures.min_width, 372);
}

#[test]
fn commands_layouts_385() {
    optimum(385, 0);
}

/// A tie in value keeps the earlier candidate in grid order: at 320 the
/// candidates (736, 1280) and (800, 1088) both have 11150 rows.
#[test]
fn compact_grid_order() {
    let grid = fit_compact(&fit_params());
    let order: Vec<(i64, i64)> = grid
        .rows
        .iter()
        .map(|c| (c.one_until, c.two_until))
        .collect();
    assert_eq!(order[0], (544, 896));
    assert_eq!(order[1], (544, 960));
    assert_eq!(order[7], (608, 896));
    assert_eq!(order[41], (864, 1280));
    let tied: Vec<(i64, i64)> = grid
        .rows
        .iter()
        .filter(|c| c.feasible && c.value == 11150)
        .map(|c| (c.one_until, c.two_until))
        .collect();
    assert_eq!(tied, [(736, 1280), (800, 1088)]);
}

/// The examples of `valid_layout` (0.6.x `0-spec/entaxis-ui/page.spec`), the
/// page check `eui_fit_point` applies to every grid.
#[test]
fn valid_layout_1() {
    let rule = ui_layout::page::PageLayout {
        name: "tiles".to_string(),
        variants: vec![
            ui_layout::page::frame(864, vec![0], 0, 0, 0),
            ui_layout::page::frame(0, vec![0, 0], 16, 0, 0),
        ],
    };
    assert!(valid_layout(&rule));
}

#[test]
fn valid_layout_2() {
    let rule = ui_layout::page::PageLayout {
        name: "x".to_string(),
        variants: vec![
            ui_layout::page::frame(0, vec![0], 0, 0, 0),
            ui_layout::page::frame(300, vec![0], 0, 0, 0),
        ],
    };
    assert!(!valid_layout(&rule));
}

#[test]
fn valid_layout_3() {
    let rule = ui_layout::page::PageLayout {
        name: "x".to_string(),
        variants: vec![ui_layout::page::frame(0, vec![-1, -1], 0, 0, 0)],
    };
    assert!(!valid_layout(&rule));
}
