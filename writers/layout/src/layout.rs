//! `entaxis-ui-layout`: portable horizontal layout. All lengths are logical
//! units, all dimensions include padding (0.6.x `0-spec/entaxis-ui-layout.spec`
//! and its parts `allocation.spec` and `placement.spec`).
//!
//! A function whose 0.6.x original gives an unknown value (null) for some input
//! returns an `Opt` record, absent there; one whose original stops with an
//! error returns a `Checked` record holding the error's message.

use std::collections::BTreeMap;

use crate::num;
use crate::opt::{
    OptBool, OptListOfNum, OptNum, OptStr, default_bool, default_num, default_str, distinct_texts,
    lookup_num, no_num, no_nums, some_num, some_nums,
};

/// Request on one axis. Missing requests use Hug. Fill defaults to weight one.
#[derive(Clone, Debug, PartialEq)]
pub struct Size {
    pub kind: String,
    pub value: OptNum,
    pub min: OptNum,
    pub max: OptNum,
}

/// `Size?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptSize {
    pub present: bool,
    pub value: Size,
}

/// Named ancestor or viewport offers made before measuring a branch.
#[derive(Clone, Debug, PartialEq)]
pub struct Variant {
    pub name: String,
    pub ancestor: OptStr,
    pub min_width: OptNum,
    pub max_width: OptNum,
}

/// Selected branch or the rejection code.
#[derive(Clone, Debug, PartialEq)]
pub struct Choice {
    pub selected: String,
    pub code: String,
}

/// A browser or native text measurement at the allocated width.
#[derive(Clone, Debug, PartialEq)]
pub struct Measurement {
    pub width: f64,
    pub height: f64,
}

/// `List<Measurement>?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptListOfMeasurement {
    pub present: bool,
    pub value: Vec<Measurement>,
}

/// Entries arrive in reading order. An absent branch contributes no entry.
#[derive(Clone, Debug, PartialEq)]
pub struct Child {
    pub id: String,
    pub width: OptSize,
    pub height: OptSize,
    pub preferred_width: OptNum,
    pub preferred_height: OptNum,
    pub measurements: OptListOfMeasurement,
    pub required: OptBool,
}

/// A missing extent is content-sized. Scroll uses an unbounded content axis
/// inside a bounded viewport.
#[derive(Clone, Debug, PartialEq)]
pub struct Layout {
    pub id: String,
    pub kind: String,
    pub width: OptNum,
    pub height: OptNum,
    pub padding: OptNum,
    pub border: OptNum,
    pub gap: OptNum,
    pub direction: OptStr,
    pub writing: OptStr,
    pub align: OptStr,
    pub distribution: OptStr,
    pub overflow: OptStr,
    pub scroll_axis: OptStr,
}

/// Visual rectangle with physical coordinates and source-order paint index.
#[derive(Clone, Debug, PartialEq)]
pub struct Frame {
    pub id: String,
    pub x: f64,
    pub y: f64,
    pub width: f64,
    pub height: f64,
    pub z: i64,
}

/// A local layout diagnosis, joined to source locations by the adapter.
#[derive(Clone, Debug, PartialEq)]
pub struct Finding {
    pub code: String,
    pub parent: String,
    pub axis: String,
    pub path: Vec<String>,
    pub correction: String,
    pub deficit: OptNum,
    pub reservations: OptListOfNum,
    pub gap_space: OptNum,
}

/// The measured box, placed children and all observations.
#[derive(Clone, Debug, PartialEq)]
pub struct Result {
    pub width: f64,
    pub height: f64,
    pub frames: Vec<Frame>,
    pub findings: Vec<Finding>,
}

/// One child projected to one axis.
#[derive(Clone, Debug, PartialEq)]
pub struct Demand {
    pub id: String,
    pub size: Size,
    pub preferred: OptNum,
}

/// Bookkeeping for redistributing spare space after freezing capped fills.
#[derive(Clone, Debug, PartialEq)]
pub struct Shares {
    pub widths: Vec<f64>,
    pub remaining: f64,
}

/// Sizes and offsets are both in logical order. Mirroring and snapping happen
/// later.
#[derive(Clone, Debug, PartialEq)]
pub struct Axis {
    pub inner: f64,
    pub sizes: Vec<f64>,
    pub offsets: Vec<f64>,
    pub findings: Vec<Finding>,
}

/// `Choice?`: 0.6.x's choice is unknown (null) when no variant matches.
#[derive(Clone, Debug, PartialEq)]
pub struct OptChoice {
    pub present: bool,
    pub value: Choice,
}

/// `Axis?`: unknown (null) when a request lacks the value it needs.
#[derive(Clone, Debug, PartialEq)]
pub struct OptAxis {
    pub present: bool,
    pub value: Axis,
}

/// A frame or the error 0.6.x stops with: `error` holds its message, and is
/// empty when `value` holds the frame.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedFrame {
    pub error: String,
    pub value: Frame,
}

/// Shares or the error they are refused with (`error` empty for shares).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedShares {
    pub error: String,
    pub value: Shares,
}

/// Findings or the error they are refused with (`error` empty otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedFindings {
    pub error: String,
    pub value: Vec<Finding>,
}

/// A result, an unknown result (`present` false), or the error it is refused
/// with (`error` holds its message, empty otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedResult {
    pub error: String,
    pub present: bool,
    pub value: Result,
}

/// A frame of zeros, the value beside an error.
fn zero_frame() -> Frame {
    Frame {
        id: String::new(),
        x: 0.0,
        y: 0.0,
        width: 0.0,
        height: 0.0,
        z: 0,
    }
}

/// A present choice.
fn some_choice(selected: &str, code: &str) -> OptChoice {
    OptChoice {
        present: true,
        value: Choice {
            selected: selected.to_string(),
            code: code.to_string(),
        },
    }
}

/// An unknown choice.
pub fn no_choice() -> OptChoice {
    OptChoice {
        present: false,
        value: Choice {
            selected: String::new(),
            code: String::new(),
        },
    }
}

/// A known axis.
fn some_axis(value: Axis) -> OptAxis {
    OptAxis {
        present: true,
        value,
    }
}

/// An unknown axis.
fn no_axis() -> OptAxis {
    OptAxis {
        present: false,
        value: Axis {
            inner: 0.0,
            sizes: Vec::new(),
            offsets: Vec::new(),
            findings: Vec::new(),
        },
    }
}

/// A present size.
pub fn some_size(value: &Size) -> OptSize {
    OptSize {
        present: true,
        value: value.clone(),
    }
}

/// An absent size.
pub fn no_size() -> OptSize {
    OptSize {
        present: false,
        value: Size {
            kind: String::new(),
            value: no_num(),
            min: no_num(),
            max: no_num(),
        },
    }
}

/// A present list of measurements.
pub fn some_measurements(value: &[Measurement]) -> OptListOfMeasurement {
    OptListOfMeasurement {
        present: true,
        value: value.to_vec(),
    }
}

/// An absent list of measurements.
pub fn no_measurements() -> OptListOfMeasurement {
    OptListOfMeasurement {
        present: false,
        value: Vec::new(),
    }
}

/// `default(ms, [])` of measurements.
pub fn default_measurements(ms: &OptListOfMeasurement) -> Vec<Measurement> {
    if ms.present {
        ms.value.clone()
    } else {
        Vec::new()
    }
}

/// `{kind: "hug"}`.
fn hug() -> Size {
    Size {
        kind: "hug".to_string(),
        value: no_num(),
        min: no_num(),
        max: no_num(),
    }
}

/// `c[axis]`: the child's request on an axis, absent for any other name.
fn child_size(c: &Child, axis: &str) -> OptSize {
    if axis == "width" {
        c.width.clone()
    } else if axis == "height" {
        c.height.clone()
    } else {
        no_size()
    }
}

/// `box[axis]`: the box's extent on an axis, absent for any other name.
pub fn layout_extent(box_: &Layout, axis: &str) -> OptNum {
    if axis == "width" {
        box_.width.clone()
    } else if axis == "height" {
        box_.height.clone()
    } else {
        no_num()
    }
}

/// A finding without deficit, reservations or gap space.
pub fn plain_finding(
    code: &str,
    parent: &str,
    axis: &str,
    path: Vec<String>,
    correction: &str,
) -> Finding {
    Finding {
        code: code.to_string(),
        parent: parent.to_string(),
        axis: axis.to_string(),
        path,
        correction: correction.to_string(),
        deficit: no_num(),
        reservations: no_nums(),
        gap_space: no_num(),
    }
}

/// `len(set(xs)) == len(xs)` of numbers.
fn distinct_numbers(xs: &[f64]) -> bool {
    let n = xs.len() as i64;
    for i in 0..n {
        for j in 0..i {
            if xs[i as usize] == xs[j as usize] {
                return false;
            }
        }
    }
    true
}

/// Choose only from complete ordered predicates. The caller supplies ancestor
/// bounds only. Valid variants of which none matches (a negative viewport
/// offer fails even the fallback) give an unknown choice, as 0.6.x's null.
pub fn eui_variant(offers: &BTreeMap<String, f64>, variants: &[Variant]) -> OptChoice {
    let n = variants.len() as i64;
    let mut names = Vec::new();
    for v in variants {
        names.push(v.name.clone());
    }
    let mut valid = n > 0 && distinct_texts(&names);
    if valid {
        for i in 0..n {
            if !eui_variant_valid(offers, &variants[i as usize], i == n - 1) {
                valid = false;
                break;
            }
        }
    }
    if !valid {
        return some_choice("", "UI103");
    }
    for v in variants {
        if eui_matches_offer(offers, v) {
            return some_choice(&v.name, "");
        }
    }
    no_choice()
}

/// A final unconditional fallback is mandatory and precedents need definite
/// offers.
pub fn eui_variant_valid(offers: &BTreeMap<String, f64>, v: &Variant, fallback: bool) -> bool {
    let name = default_str(&v.ancestor, "viewport");
    let low = default_num(&v.min_width, 0.0);
    if v.name.is_empty() {
        return false;
    }
    if fallback {
        !v.ancestor.present && !v.min_width.present && !v.max_width.present
    } else {
        let offered = lookup_num(offers, &name);
        !name.is_empty()
            && name != "self"
            && offered.present
            && offered.value >= 0.0
            && (v.min_width.present || v.max_width.present)
            && low >= 0.0
            && low <= default_num(&v.max_width, low)
    }
}

/// Inclusive endpoints, first match in source order.
pub fn eui_matches_offer(offers: &BTreeMap<String, f64>, v: &Variant) -> bool {
    let offered = default_num(
        &lookup_num(offers, &default_str(&v.ancestor, "viewport")),
        0.0,
    );
    offered >= default_num(&v.min_width, 0.0) && offered <= default_num(&v.max_width, offered)
}

/// A missing request is Hug. Preferred dimensions come from the target.
pub fn eui_demand(c: &Child, axis: &str, preferred: &OptNum) -> Demand {
    let s = child_size(c, axis);
    Demand {
        id: c.id.clone(),
        size: if s.present { s.value } else { hug() },
        preferred: preferred.clone(),
    }
}

/// Bound a request without rounding.
pub fn eui_clamp(v: f64, s: &Size) -> f64 {
    let n = num::max(v, default_num(&s.min, 0.0));
    num::min(n, default_num(&s.max, n))
}

/// Fraction always uses the inner extent before gaps. Fill starts at its
/// minimum. A Fraction or Fixed request without its value gives an unknown
/// reservation, as in 0.6.x.
pub fn eui_reserve(d: &Demand, inner: f64) -> OptNum {
    let s = &d.size;
    let needs_value = s.kind == "fraction" || s.kind == "fixed";
    if needs_value && !s.value.present {
        return no_num();
    }
    let v = if s.kind == "fill" {
        0.0
    } else if s.kind == "fraction" {
        s.value.value * inner
    } else if s.kind == "fixed" {
        s.value.value
    } else {
        default_num(&d.preferred, 0.0)
    };
    some_num(eui_clamp(v, s))
}

/// Only unsaturated Fill children share the remaining budget.
pub fn eui_weight(s: &Size, n: f64) -> f64 {
    if s.kind == "fill" && (!s.max.present || n < s.max.value) {
        default_num(&s.value, 1.0)
    } else {
        0.0
    }
}

/// One round issues all shares simultaneously. Each incomplete round caps at
/// least one child. Widths and demands of different lengths are refused (org
/// decision P-L3).
pub fn eui_redistribute(demands: &[Demand], a: &Shares) -> CheckedShares {
    let n = demands.len() as i64;
    if a.widths.len() as i64 != n {
        return CheckedShares {
            error: format!(
                "eui_redistribute(): {} demands, {} widths",
                n,
                a.widths.len() as i64
            ),
            value: Shares {
                widths: Vec::new(),
                remaining: 0.0,
            },
        };
    }
    let mut weights = Vec::new();
    for i in 0..n {
        weights.push(eui_weight(&demands[i as usize].size, a.widths[i as usize]));
    }
    let total = num::sum(&weights);
    if total == 0.0 {
        return CheckedShares {
            error: String::new(),
            value: a.clone(),
        };
    }
    let mut next = Vec::new();
    for i in 0..n {
        let k = i as usize;
        next.push(eui_clamp(
            a.widths[k] + a.remaining * (weights[k] / total),
            &demands[k].size,
        ));
    }
    let remaining = num::max(0.0, a.remaining - (num::sum(&next) - num::sum(&a.widths)));
    CheckedShares {
        error: String::new(),
        value: Shares {
            widths: next,
            remaining,
        },
    }
}

/// A child's offset within its free space. Space-between is handled by the
/// gap.
pub fn eui_offset(mode: &str, spare: f64) -> f64 {
    if mode == "end" {
        spare
    } else if mode == "center" {
        spare / 2.0
    } else {
        0.0
    }
}

/// Place starts cumulatively in logical order.
pub fn eui_positions(sizes: &[f64], gap: f64, distribution: &str, spare: f64) -> Vec<f64> {
    let n = sizes.len() as i64;
    let between = if distribution == "space-between" && n > 1 {
        spare / ((n - 1) as f64)
    } else {
        0.0
    };
    let mut edge = eui_offset(distribution, spare);
    let mut edges = Vec::new();
    for size in sizes {
        edges.push(edge);
        edge = edge + *size + gap + between;
    }
    edges
}

/// Required space is reported per child. A sub-pixel floating point residue is
/// harmless.
pub fn eui_deficit(
    box_: &Layout,
    axis: &str,
    sizes: &[f64],
    gaps: f64,
    delta: f64,
) -> Vec<Finding> {
    if delta <= 0.0000001 {
        return Vec::new();
    }
    vec![Finding {
        code: "UI102".to_string(),
        parent: box_.id.clone(),
        axis: axis.to_string(),
        path: vec![box_.id.clone(), axis.to_string()],
        correction: "Increase the offer or reduce the reservations.".to_string(),
        deficit: some_num(delta),
        reservations: some_nums(sizes.to_vec()),
        gap_space: some_num(gaps),
    }]
}

/// A flexible request without an independent basis cannot be measured.
pub fn eui_unresolved(box_: &Layout, axis: &str, ds: &[Demand], linear: bool) -> Vec<Finding> {
    let mut basis = false;
    if !linear {
        for d in ds {
            if d.size.kind == "fixed" || d.preferred.present || default_num(&d.size.min, 0.0) > 0.0
            {
                basis = true;
                break;
            }
        }
    }
    let mut out = Vec::new();
    for d in ds {
        if d.size.kind == "fraction" || (d.size.kind == "fill" && !basis) {
            let path = vec![
                box_.id.clone() + "." + axis,
                d.id.clone() + "." + &d.size.kind,
                box_.id.clone() + "." + axis,
            ];
            out.push(plain_finding(
                "UI101",
                &box_.id,
                axis,
                path,
                "Bound the axis or choose Hug.",
            ));
        }
    }
    out
}

/// Reserve the main axis, then repeatedly share remaining space, then
/// distribute. Unknown when a reservation is (a request without its value).
pub fn eui_linear(box_: &Layout, axis: &str, extent: &OptNum, ds: &[Demand]) -> OptAxis {
    let gap = default_num(&box_.gap, 0.0);
    let gaps = ((ds.len() as i64 - 1).max(0) as f64) * gap;
    let mut base = Vec::new();
    for d in ds {
        let r = eui_reserve(d, default_num(extent, 0.0));
        if !r.present {
            return no_axis();
        }
        base.push(r.value);
    }
    let needed = num::sum(&base) + gaps;
    let inner = default_num(extent, needed);
    let mut allocated = Shares {
        widths: base.clone(),
        remaining: num::max(0.0, inner - needed),
    };
    for d in ds {
        if d.size.kind == "fill" && allocated.remaining > 0.0 {
            let shared = eui_redistribute(ds, &allocated);
            if !shared.error.is_empty() {
                panic!("eui_linear(): one width per demand");
            }
            allocated = shared.value;
        }
    }
    let offsets = eui_positions(
        &allocated.widths,
        gap,
        &default_str(&box_.distribution, "start"),
        allocated.remaining,
    );
    some_axis(Axis {
        inner,
        sizes: allocated.widths,
        offsets,
        findings: eui_deficit(box_, axis, &base, gaps, needed - inner),
    })
}

/// The intrinsic contribution of a Fill on the cross axis is measured before
/// stretching. Unknown when the reservation is.
pub fn eui_intrinsic(d: &Demand) -> OptNum {
    if d.size.kind == "fill" {
        some_num(eui_clamp(default_num(&d.preferred, 0.0), &d.size))
    } else {
        eui_reserve(d, 0.0)
    }
}

/// Stack and the cross axis of a linear container offer one rectangle to
/// every child. Unknown when a reservation is.
pub fn eui_shared(box_: &Layout, axis: &str, extent: &OptNum, ds: &[Demand]) -> OptAxis {
    let mut widest = 0.0;
    for d in ds {
        let r = eui_intrinsic(d);
        if !r.present {
            return no_axis();
        }
        widest = num::max(widest, r.value);
    }
    let inner = default_num(extent, widest);
    let mut sizes = Vec::new();
    for d in ds {
        if d.size.kind == "fill" {
            sizes.push(eui_clamp(inner, &d.size));
        } else {
            let r = eui_reserve(d, inner);
            if !r.present {
                return no_axis();
            }
            sizes.push(r.value);
        }
    }
    let mode = default_str(&box_.align, "start");
    let mut peak = 0.0;
    for size in &sizes {
        peak = num::max(peak, *size);
    }
    let mut offsets = Vec::new();
    for size in &sizes {
        offsets.push(eui_offset(&mode, num::max(0.0, inner - *size)));
    }
    let findings = eui_deficit(box_, axis, &sizes, 0.0, peak - inner);
    some_axis(Axis {
        inner,
        sizes,
        offsets,
        findings,
    })
}

/// A scroll viewport does not constrain its content on the scrolling axis.
/// Unknown when a reservation is.
pub fn eui_axis(box_: &Layout, axis: &str, inset: f64, ds: &[Demand]) -> OptAxis {
    let scroll =
        box_.kind == "scroll" && box_.scroll_axis.present && box_.scroll_axis.value == axis;
    let linear = scroll
        || (axis == "width" && box_.kind == "row")
        || (axis == "height" && box_.kind == "column");
    let own = layout_extent(box_, axis);
    let extent = if scroll || !own.present {
        no_num()
    } else {
        some_num(num::max(0.0, own.value - 2.0 * inset))
    };
    let issues = if extent.present {
        Vec::new()
    } else {
        eui_unresolved(box_, axis, ds, linear)
    };
    if !issues.is_empty() {
        some_axis(Axis {
            inner: 0.0,
            sizes: Vec::new(),
            offsets: Vec::new(),
            findings: issues,
        })
    } else if linear {
        eui_linear(box_, axis, &extent, ds)
    } else {
        eui_shared(box_, axis, &extent, ds)
    }
}

/// Check units and bounds before the solver sees a request.
pub fn eui_size_valid(s: &OptSize) -> bool {
    if !s.present {
        return true;
    }
    let r = &s.value;
    let low = default_num(&r.min, 0.0);
    if !(low >= 0.0 && default_num(&r.max, low) >= low) {
        return false;
    }
    if r.kind == "fixed" {
        r.value.present && eui_clamp(r.value.value, r) == r.value.value
    } else if r.kind == "fraction" {
        r.value.present && r.value.value >= 0.0 && r.value.value <= 1.0
    } else if r.kind == "fill" {
        default_num(&r.value, 1.0) > 0.0
    } else {
        r.kind == "hug" && !r.value.present
    }
}

/// A measurement corresponds to a single offered width.
pub fn eui_child_valid(c: &Child) -> bool {
    let ms = default_measurements(&c.measurements);
    if c.id.is_empty()
        || !eui_size_valid(&c.width)
        || !eui_size_valid(&c.height)
        || default_num(&c.preferred_width, 0.0) < 0.0
        || default_num(&c.preferred_height, 0.0) < 0.0
    {
        return false;
    }
    let mut widths = Vec::new();
    for m in &ms {
        widths.push(m.width);
    }
    if !distinct_numbers(&widths) {
        return false;
    }
    for m in &ms {
        if !(m.width >= 0.0 && m.height >= 0.0) {
            return false;
        }
    }
    true
}

/// The initial profile supports horizontal writing in either inline direction.
pub fn eui_box_problems(box_: &Layout, cs: &[Child]) -> Vec<Finding> {
    let kind = &box_.kind;
    let direction = default_str(&box_.direction, "ltr");
    let overflow = default_str(&box_.overflow, "visible");
    let align = default_str(&box_.align, "start");
    let distribution = default_str(&box_.distribution, "start");
    let unsupported = !(kind == "row" || kind == "column" || kind == "stack" || kind == "scroll")
        || default_str(&box_.writing, "horizontal-tb") != "horizontal-tb"
        || !(direction == "ltr" || direction == "rtl")
        || !(overflow == "visible"
            || overflow == "scroll"
            || overflow == "clip"
            || overflow == "ellipsis")
        || !(align == "start" || align == "center" || align == "end")
        || !(distribution == "start"
            || distribution == "center"
            || distribution == "end"
            || distribution == "space-between");
    let scroll_axis = &box_.scroll_axis;
    let invalid = box_.id.is_empty()
        || default_num(&box_.gap, 0.0) < 0.0
        || default_num(&box_.padding, 0.0) < 0.0
        || default_num(&box_.border, 0.0) < 0.0
        || default_num(&box_.width, 0.0) < 0.0
        || default_num(&box_.height, 0.0) < 0.0
        || (box_.kind == "scroll"
            && (!(scroll_axis.present
                && (scroll_axis.value == "width" || scroll_axis.value == "height"))
                || !layout_extent(box_, &scroll_axis.value).present));
    let mut bad = Vec::new();
    for c in cs {
        if !eui_child_valid(c) {
            bad.push(c.id.clone());
        }
    }
    let mut ids = Vec::new();
    for c in cs {
        ids.push(c.id.clone());
    }
    if unsupported {
        vec![plain_finding(
            "UI401",
            &box_.id,
            "",
            vec![box_.id.clone()],
            "Choose a supported horizontal layout and overflow policy.",
        )]
    } else if invalid || !bad.is_empty() {
        let mut path = vec![box_.id.clone()];
        for id in &bad {
            path.push(id.clone());
        }
        vec![plain_finding(
            "UI100",
            &box_.id,
            "",
            path,
            "Use valid sizes and bounds and give Scroll a definite viewport.",
        )]
    } else if !distinct_texts(&ids) {
        vec![plain_finding(
            "UI012",
            &box_.id,
            "",
            vec![box_.id.clone()],
            "Choose unique child identities.",
        )]
    } else {
        Vec::new()
    }
}

/// Text goes back to the measuring target once its width is known.
pub fn eui_measured_height(c: &Child, width: f64) -> OptNum {
    for m in &default_measurements(&c.measurements) {
        if num::abs(m.width - width) < 0.0000001 {
            return some_num(m.height);
        }
    }
    c.preferred_height.clone()
}

/// Keep identity and z-order independent of the reading direction. A child
/// index beyond an axis list is refused (org decision P-L3).
pub fn eui_frame(
    box_: &Layout,
    child: &Child,
    inset: f64,
    x: &Axis,
    y: &Axis,
    i: i64,
) -> CheckedFrame {
    let mut entries = x.sizes.len() as i64;
    if (x.offsets.len() as i64) < entries {
        entries = x.offsets.len() as i64;
    }
    if (y.sizes.len() as i64) < entries {
        entries = y.sizes.len() as i64;
    }
    if (y.offsets.len() as i64) < entries {
        entries = y.offsets.len() as i64;
    }
    if i < 0 || i >= entries {
        return CheckedFrame {
            error: format!("eui_frame(): child index {}, {} axis entries", i, entries),
            value: zero_frame(),
        };
    }
    let rtl = default_str(&box_.direction, "ltr") == "rtl";
    let right = default_num(&box_.width, x.inner + 2.0 * inset) - inset;
    let k = i as usize;
    CheckedFrame {
        error: String::new(),
        value: Frame {
            id: child.id.clone(),
            x: if rtl {
                right - x.offsets[k] - x.sizes[k]
            } else {
                inset + x.offsets[k]
            },
            y: inset + y.offsets[k],
            width: x.sizes[k],
            height: y.sizes[k],
            z: i,
        },
    }
}

/// A required action cannot be clipped or ellipsized out of reach. Frames and
/// children of different counts, or a frame whose `z` names no child, are
/// refused (org decision P-L3).
pub fn eui_clip_problems(
    box_: &Layout,
    cs: &[Child],
    frames: &[Frame],
    width: f64,
    height: f64,
) -> CheckedFindings {
    let n = cs.len() as i64;
    if frames.len() as i64 != n {
        return CheckedFindings {
            error: format!(
                "eui_clip_problems(): {} frames, {} children",
                frames.len() as i64,
                n
            ),
            value: Vec::new(),
        };
    }
    for f in frames {
        if f.z < 0 || f.z >= n {
            return CheckedFindings {
                error: format!("eui_clip_problems(): frame z {}, {} children", f.z, n),
                value: Vec::new(),
            };
        }
    }
    let overflow = &box_.overflow;
    let clip = overflow.present
        && (overflow.value == "clip" || overflow.value == "ellipsis")
        && box_.kind != "scroll";
    let scroll_axis = &box_.scroll_axis;
    let clip_x =
        clip || (box_.kind == "scroll" && scroll_axis.present && scroll_axis.value == "height");
    let clip_y =
        clip || (box_.kind == "scroll" && scroll_axis.present && scroll_axis.value == "width");
    let mut out = Vec::new();
    for f in frames {
        let required = default_bool(&cs[f.z as usize].required, false);
        let hidden = f.width <= 0.0
            || f.height <= 0.0
            || (clip_x && (f.x < -0.0000001 || f.x + f.width > width + 0.0000001))
            || (clip_y && (f.y < -0.0000001 || f.y + f.height > height + 0.0000001));
        if required && hidden {
            out.push(plain_finding(
                "UI104",
                &box_.id,
                "",
                vec![box_.id.clone(), f.id.clone()],
                "Make the action reachable or choose scrolling.",
            ));
        }
    }
    CheckedFindings {
        error: String::new(),
        value: out,
    }
}

/// Invalid input and cycles carry no usable geometry.
pub fn eui_reject_layout(box_: &Layout, issues: &[Finding]) -> Result {
    Result {
        width: num::max(0.0, default_num(&box_.width, 0.0)),
        height: num::max(0.0, default_num(&box_.height, 0.0)),
        frames: Vec::new(),
        findings: issues.to_vec(),
    }
}

/// Resolve width first, then use measured text heights for the block axis.
pub fn eui_place_layout(box_: &Layout, cs: &[Child], inset: f64, x: &Axis) -> CheckedResult {
    let n = cs.len() as i64;
    let mut entries = x.sizes.len() as i64;
    if (x.offsets.len() as i64) != entries {
        entries = x.offsets.len() as i64;
    }
    if x.sizes.len() as i64 != n || entries != n {
        let shown = if x.sizes.len() as i64 != n {
            x.sizes.len() as i64
        } else {
            entries
        };
        return CheckedResult {
            error: format!("eui_place_layout(): {} children, {} axis entries", n, shown),
            present: false,
            value: eui_reject_layout(box_, &Vec::new()),
        };
    }
    let mut missing = Vec::new();
    for i in 0..n {
        let k = i as usize;
        let ms = default_measurements(&cs[k].measurements);
        if !ms.is_empty() {
            let mut measured = false;
            for m in &ms {
                if num::abs(m.width - x.sizes[k]) < 0.0000001 {
                    measured = true;
                    break;
                }
            }
            if !measured {
                missing.push(i);
            }
        }
    }
    let mut ds = Vec::new();
    for i in 0..n {
        let k = i as usize;
        ds.push(eui_demand(
            &cs[k],
            "height",
            &eui_measured_height(&cs[k], x.sizes[k]),
        ));
    }
    let width = default_num(&box_.width, x.inner + 2.0 * inset);
    if !missing.is_empty() {
        let mut issues = Vec::new();
        for i in &missing {
            let k = *i as usize;
            let mut f = plain_finding(
                "UI105",
                &box_.id,
                "width",
                vec![box_.id.clone(), cs[k].id.clone()],
                "Supply a measurement at the allocated width.",
            );
            f.reservations = some_nums(vec![x.sizes[k]]);
            issues.push(f);
        }
        return known_result(eui_reject_layout(box_, &issues));
    }
    let known = eui_axis(box_, "height", inset, &ds);
    if !known.present {
        return CheckedResult {
            error: String::new(),
            present: false,
            value: eui_reject_layout(box_, &Vec::new()),
        };
    }
    let y = known.value;
    let height = default_num(&box_.height, y.inner + 2.0 * inset);
    let mut findings = x.findings.clone();
    for f in &y.findings {
        findings.push(f.clone());
    }
    if y.sizes.len() != cs.len() {
        return known_result(eui_reject_layout(box_, &findings));
    }
    let mut frames = Vec::new();
    for i in 0..n {
        let framed = eui_frame(box_, &cs[i as usize], inset, x, &y, i);
        if !framed.error.is_empty() {
            panic!("eui_place_layout(): checked axis lists hold every child");
        }
        frames.push(framed.value);
    }
    let clipped = eui_clip_problems(box_, cs, &frames, width, height);
    if !clipped.error.is_empty() {
        panic!("eui_place_layout(): one frame per child");
    }
    for f in &clipped.value {
        findings.push(f.clone());
    }
    known_result(Result {
        width,
        height,
        frames,
        findings,
    })
}

/// A known result.
fn known_result(value: Result) -> CheckedResult {
    CheckedResult {
        error: String::new(),
        present: true,
        value,
    }
}

/// Lay out one sibling group. Validate before measuring and preserve
/// reservations on deficit.
pub fn eui_layout(box_: &Layout, children: &[Child]) -> Result {
    let issues = if children.len() as i64 > 1024 {
        vec![plain_finding(
            "UI106",
            &box_.id,
            "",
            vec![box_.id.clone()],
            "Limit a layout group to 1024 children.",
        )]
    } else {
        eui_box_problems(box_, children)
    };
    let inset = default_num(&box_.padding, 0.0) + default_num(&box_.border, 0.0);
    if !issues.is_empty() {
        return eui_reject_layout(box_, &issues);
    }
    let mut ds = Vec::new();
    for c in children {
        ds.push(eui_demand(c, "width", &c.preferred_width));
    }
    let known = eui_axis(box_, "width", inset, &ds);
    if !known.present {
        panic!("eui_layout(): a validated request lacks its value");
    }
    let x = known.value;
    if x.sizes.len() != children.len() {
        return eui_reject_layout(box_, &x.findings);
    }
    let placed = eui_place_layout(box_, children, inset, &x);
    if !placed.error.is_empty() || !placed.present {
        panic!("eui_layout(): a validated request lacks its value");
    }
    placed.value
}

/// Round boundary coordinates together on a declared physical scale. A zero
/// scale is 0.6.x's error `eui_snap(): division by zero`.
pub fn eui_snap(f: &Frame, scale: f64) -> CheckedFrame {
    if scale == 0.0 {
        return CheckedFrame {
            error: "eui_snap(): division by zero".to_string(),
            value: zero_frame(),
        };
    }
    let x = num::round(f.x * scale);
    let y = num::round(f.y * scale);
    CheckedFrame {
        error: String::new(),
        value: Frame {
            id: f.id.clone(),
            x: x / scale,
            y: y / scale,
            width: (num::round((f.x + f.width) * scale) - x) / scale,
            height: (num::round((f.y + f.height) * scale) - y) / scale,
            z: f.z,
        },
    }
}
