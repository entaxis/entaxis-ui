//! Builders for the records of the 0.6.x fixtures: a field the fixture leaves
//! out is absent.

#![allow(dead_code)]

use std::collections::BTreeMap;

use ui_layout::engine::{UiInstance, UiTree};
use ui_layout::layout::{Child, Layout, Measurement, Size, Variant};

/// `{kind, value, min, max}`.
pub fn size(kind: &str, value: Option<f64>, min: Option<f64>, max: Option<f64>) -> Size {
    Size {
        kind: kind.to_string(),
        value,
        min,
        max,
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
            width: None,
            height: None,
            preferred_width: None,
            preferred_height: None,
            measurements: None,
            required: None,
        })
    }
    pub fn w(mut self, x: Size) -> C {
        self.0.width = Some(x);
        self
    }
    pub fn h(mut self, x: Size) -> C {
        self.0.height = Some(x);
        self
    }
    pub fn pw(mut self, x: f64) -> C {
        self.0.preferred_width = Some(x);
        self
    }
    pub fn ph(mut self, x: f64) -> C {
        self.0.preferred_height = Some(x);
        self
    }
    pub fn ms(mut self, xs: &[(f64, f64)]) -> C {
        let ms: Vec<Measurement> = xs
            .iter()
            .map(|&(width, height)| Measurement { width, height })
            .collect();
        self.0.measurements = Some(ms);
        self
    }
    pub fn required(mut self, x: bool) -> C {
        self.0.required = Some(x);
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
            width: None,
            height: None,
            padding: None,
            border: None,
            gap: None,
            direction: None,
            writing: None,
            align: None,
            distribution: None,
            overflow: None,
            scroll_axis: None,
        })
    }
    pub fn width(mut self, x: f64) -> B {
        self.0.width = Some(x);
        self
    }
    pub fn width_opt(mut self, x: Option<f64>) -> B {
        self.0.width = x;
        self
    }
    pub fn height(mut self, x: f64) -> B {
        self.0.height = Some(x);
        self
    }
    pub fn padding(mut self, x: f64) -> B {
        self.0.padding = Some(x);
        self
    }
    pub fn border(mut self, x: f64) -> B {
        self.0.border = Some(x);
        self
    }
    pub fn gap(mut self, x: f64) -> B {
        self.0.gap = Some(x);
        self
    }
    pub fn direction(mut self, x: &str) -> B {
        self.0.direction = Some(x.to_string());
        self
    }
    pub fn writing(mut self, x: &str) -> B {
        self.0.writing = Some(x.to_string());
        self
    }
    pub fn align(mut self, x: &str) -> B {
        self.0.align = Some(x.to_string());
        self
    }
    pub fn distribution(mut self, x: &str) -> B {
        self.0.distribution = Some(x.to_string());
        self
    }
    pub fn overflow(mut self, x: &str) -> B {
        self.0.overflow = Some(x.to_string());
        self
    }
    pub fn scroll_axis(mut self, x: &str) -> B {
        self.0.scroll_axis = Some(x.to_string());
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
        ancestor: ancestor.map(|a| a.to_string()),
        min_width,
        max_width,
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
