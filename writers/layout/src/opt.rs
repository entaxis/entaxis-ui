//! Results that hold an error in place of a value, and what the packages read
//! of a list, a map or an optional text.
//!
//! A map is read by a loop over its entries in key order: cir-read-rust reads
//! no lookup by key (cir `docs/cir.md` §6.4).

use std::collections::{BTreeMap, BTreeSet};

/// An int, an unknown int (`present` false), or the error 0.6.x stops with
/// (`error` holds its message, empty otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedInt {
    pub error: String,
    pub present: bool,
    pub value: i64,
}

/// A Boolean or the error it is refused with (`error` holds the message,
/// empty otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedBool {
    pub error: String,
    pub value: bool,
}

/// A known int.
pub fn checked_int(value: i64) -> CheckedInt {
    CheckedInt {
        error: String::new(),
        present: true,
        value,
    }
}

/// The error `message` in place of an int.
pub fn failed_int(message: &str) -> CheckedInt {
    CheckedInt {
        error: message.to_string(),
        present: false,
        value: 0,
    }
}

/// The text, or `d` when it is absent.
pub fn text_or(x: &Option<String>, d: &str) -> String {
    match x {
        Some(text) => text.clone(),
        None => d.to_string(),
    }
}

/// `m[key]` of a map of numbers: `None` when the map has no such key.
pub fn lookup_num(m: &BTreeMap<String, f64>, key: &str) -> Option<f64> {
    for (k, v) in m {
        if k == key {
            return Some(*v);
        }
    }
    None
}

/// `m[key]` of a map of texts: `None` when the map has no such key.
pub fn lookup_str(m: &BTreeMap<String, String>, key: &str) -> Option<String> {
    for (k, v) in m {
        if k == key {
            return Some(v.clone());
        }
    }
    None
}

/// `contains(xs, x)` of texts.
pub fn contains_text(xs: &[String], x: &str) -> bool {
    xs.iter().any(|y| y == x)
}

/// `len(set(xs)) == len(xs)` of texts.
pub fn distinct_texts(xs: &[String]) -> bool {
    let set: BTreeSet<String> = xs.iter().cloned().collect();
    set.len() == xs.len()
}
