//! The page layout vocabulary of `entaxis-ui` that fitting reads (0.6.x
//! `0-spec/entaxis-ui/page.spec`): `PageVariant`, `PageLayout`, `frame`,
//! `page_frame` and `valid_layout`.

use crate::int;
use crate::opt::{CheckedBool, OptBool};
use crate::text::char_at;

/// Logical pixels at the default text size. Tracks are equal shares (0), fixed
/// extents (>0), or withheld children (-1). Zero limit leaves the frame
/// unbounded. Inset is per edge inside that limit.
#[derive(Clone, Debug, PartialEq)]
pub struct PageVariant {
    pub max: i64,
    pub tracks: Vec<i64>,
    pub gap: i64,
    pub limit: i64,
    pub inset: i64,
    pub leading: OptBool,
}

/// `PageVariant?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptPageVariant {
    pub present: bool,
    pub value: PageVariant,
}

/// The first inclusive upper bound that matches wins. The final zero bound is
/// the default.
#[derive(Clone, Debug, PartialEq)]
pub struct PageLayout {
    pub name: String,
    pub variants: Vec<PageVariant>,
}

/// `PageLayout?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptPageLayout {
    pub present: bool,
    pub value: PageLayout,
}

/// One reusable breakpoint, independent of any target's units.
pub fn frame(upper: i64, tracks: Vec<i64>, gap: i64, limit: i64, inset: i64) -> PageVariant {
    PageVariant {
        max: upper,
        tracks,
        gap,
        limit,
        inset,
        leading: OptBool {
            present: false,
            value: false,
        },
    }
}

/// Resolve the same layout for an observation, a fixture or a host: the first
/// variant whose bound admits the width, absent when none does.
pub fn page_frame(layout: &PageLayout, width: i64) -> OptPageVariant {
    for v in &layout.variants {
        if v.max == 0 || width <= v.max {
            return OptPageVariant {
                present: true,
                value: v.clone(),
            };
        }
    }
    OptPageVariant {
        present: false,
        value: frame(0, Vec::new(), 0, 0, 0),
    }
}

/// Whether `name` matches `^[a-z][a-z0-9-]*$`.
fn selector_name(name: &str) -> bool {
    let n = name.len() as i64;
    if n == 0 {
        return false;
    }
    let mut i = 0;
    while i < n {
        let c = char_at(name, i);
        if c.len() != 1 {
            return false;
        }
        let letter = c.as_str() >= "a" && c.as_str() <= "z";
        let other = (c.as_str() >= "0" && c.as_str() <= "9") || c == "-";
        if !(letter || (i > 0 && other)) {
            return false;
        }
        i += 1;
    }
    true
}

/// Reject ambiguous precedence, unsafe selector names and impossible tracks
/// before emission. `2 * inset` beyond 64 bits is refused (org decision
/// P-L2).
pub fn valid_layout(rule: &PageLayout) -> CheckedBool {
    let vs = &rule.variants;
    let n = vs.len() as i64;
    if !(selector_name(&rule.name) && n > 0 && vs[(n - 1) as usize].max == 0) {
        return verdict(false);
    }
    for i in 0..n {
        let k = i as usize;
        if !(i == n - 1 || (vs[k].max > 0 && (i == 0 || vs[(i - 1) as usize].max < vs[k].max))) {
            return verdict(false);
        }
    }
    for v in vs {
        if !(v.gap >= 0 && v.inset >= 0) {
            return verdict(false);
        }
        if v.limit != 0 {
            let mut err = String::new();
            let twice = int::mul(&mut err, "valid_layout", 2, v.inset);
            if !err.is_empty() {
                return CheckedBool {
                    error: err,
                    value: false,
                };
            }
            if v.limit <= twice {
                return verdict(false);
            }
        }
        if v.tracks.is_empty() {
            return verdict(false);
        }
        let mut sized = false;
        for w in &v.tracks {
            if *w < -1 {
                return verdict(false);
            }
            if *w >= 0 {
                sized = true;
            }
        }
        if !(sized || (v.tracks.len() == 1 && v.tracks[0] == -1)) {
            return verdict(false);
        }
    }
    verdict(true)
}

/// A known answer.
fn verdict(value: bool) -> CheckedBool {
    CheckedBool {
        error: String::new(),
        value,
    }
}
