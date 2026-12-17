//! Builders for the records of the 0.6.x fixtures: a field the fixture leaves
//! out is absent.

#![allow(dead_code)]

use std::collections::BTreeMap;

use ui_layout::engine::{UiInstance, UiTree};
use ui_layout::layout::{
    Child, Layout, Measurement, Size, Variant, no_measurements, no_size, some_measurements,
    some_size,
};
use ui_layout::opt::{OptNum, OptStr, no_bool, no_num, no_str, some_bool, some_num, some_str};

pub fn n(x: Option<f64>) -> OptNum {
    match x {
        Some(v) => some_num(v),
        None => no_num(),
    }
}

pub fn s(x: Option<&str>) -> OptStr {
    match x {
        Some(v) => some_str(v),
        None => no_str(),
    }
}

/// `{kind, value, min, max}`.
pub fn size(kind: &str, value: Option<f64>, min: Option<f64>, max: Option<f64>) -> Size {
    Size {
        kind: kind.to_string(),
        value: n(value),
        min: n(min),
        max: n(max),
    }
}

pub fn fill() -> Size {
    size("fill", None, None, None)
}

pub fn fixed(v: f64) -> Size {
    size("fixed", Some(v), None, None)
}

pub fn fraction(v: f64) -> Size {
    size("fraction", Some(v), None, None)
}

/// A child with only its id.
pub struct C(pub Child);

impl C {
    pub fn new(id: &str) -> C {
        C(Child {
            id: id.to_string(),
            width: no_size(),
            height: no_size(),
            preferred_width: no_num(),
            preferred_height: no_num(),
            measurements: no_measurements(),
            required: no_bool(),
        })
    }
    pub fn w(mut self, x: Size) -> C {
        self.0.width = some_size(&x);
        self
    }
    pub fn h(mut self, x: Size) -> C {
        self.0.height = some_size(&x);
        self
    }
    pub fn pw(mut self, x: f64) -> C {
        self.0.preferred_width = some_num(x);
        self
    }
    pub fn ph(mut self, x: f64) -> C {
        self.0.preferred_height = some_num(x);
        self
    }
    pub fn ms(mut self, xs: &[(f64, f64)]) -> C {
        let ms: Vec<Measurement> = xs
            .iter()
            .map(|&(width, height)| Measurement { width, height })
            .collect();
        self.0.measurements = some_measurements(&ms);
        self
    }
    pub fn required(mut self, x: bool) -> C {
        self.0.required = some_bool(x);
        self
    }
    pub fn build(self) -> Child {
        self.0
    }
}

/// A box with only its id and kind.
pub struct B(pub Layout);

impl B {
    pub fn new(id: &str, kind: &str) -> B {
        B(Layout {
            id: id.to_string(),
            kind: kind.to_string(),
            width: no_num(),
            height: no_num(),
            padding: no_num(),
            border: no_num(),
            gap: no_num(),
            direction: no_str(),
            writing: no_str(),
            align: no_str(),
            distribution: no_str(),
            overflow: no_str(),
            scroll_axis: no_str(),
        })
    }
    pub fn width(mut self, x: f64) -> B {
        self.0.width = some_num(x);
        self
    }
    pub fn width_opt(mut self, x: Option<f64>) -> B {
        self.0.width = n(x);
        self
    }
    pub fn height(mut self, x: f64) -> B {
        self.0.height = some_num(x);
        self
    }
    pub fn padding(mut self, x: f64) -> B {
        self.0.padding = some_num(x);
        self
    }
    pub fn border(mut self, x: f64) -> B {
        self.0.border = some_num(x);
        self
    }
    pub fn gap(mut self, x: f64) -> B {
        self.0.gap = some_num(x);
        self
    }
    pub fn direction(mut self, x: &str) -> B {
        self.0.direction = some_str(x);
        self
    }
    pub fn writing(mut self, x: &str) -> B {
        self.0.writing = some_str(x);
        self
    }
    pub fn align(mut self, x: &str) -> B {
        self.0.align = some_str(x);
        self
    }
    pub fn distribution(mut self, x: &str) -> B {
        self.0.distribution = some_str(x);
        self
    }
    pub fn overflow(mut self, x: &str) -> B {
        self.0.overflow = some_str(x);
        self
    }
    pub fn scroll_axis(mut self, x: &str) -> B {
        self.0.scroll_axis = some_str(x);
        self
    }
    pub fn build(self) -> Layout {
        self.0
    }
}

/// `{name, ancestor, min_width, max_width}`.
pub fn variant(
    name: &str,
    ancestor: Option<&str>,
    min_width: Option<f64>,
    max_width: Option<f64>,
) -> Variant {
    Variant {
        name: name.to_string(),
        ancestor: s(ancestor),
        min_width: n(min_width),
        max_width: n(max_width),
    }
}

/// A map of numbers.
pub fn nums(entries: &[(&str, f64)]) -> BTreeMap<String, f64> {
    entries.iter().map(|&(k, v)| (k.to_string(), v)).collect()
}

/// A map of texts.
pub fn texts(entries: &[(&str, &str)]) -> BTreeMap<String, String> {
    entries
        .iter()
        .map(|&(k, v)| (k.to_string(), v.to_string()))
        .collect()
}

/// A projected instance; the fields placement does not read keep the values
/// the projection gave them.
#[allow(clippy::too_many_arguments)]
pub fn instance(
    id: &str,
    path: &str,
    ancestors: &[&str],
    kind: &str,
    role: &str,
    order: &str,
    text: &str,
    layout: &[(&str, &str)],
) -> UiInstance {
    UiInstance {
        id: id.to_string(),
        path: path.to_string(),
        ancestors: ancestors.iter().map(|a| a.to_string()).collect(),
        generation: 1,
        kind: kind.to_string(),
        role: role.to_string(),
        order: order.to_string(),
        text: text.to_string(),
        name: String::new(),
        argument: String::new(),
        destination: String::new(),
        action: String::new(),
        enabled: true,
        layout: texts(layout),
        draft: String::new(),
    }
}

pub fn tree(nodes: Vec<UiInstance>) -> UiTree {
    UiTree {
        epoch: 1,
        revision: 1,
        focus: String::new(),
        nodes,
    }
}

/// Unwrap an optional for a comparison.
pub fn opt(x: &OptNum) -> Option<f64> {
    if x.present { Some(x.value) } else { None }
}
