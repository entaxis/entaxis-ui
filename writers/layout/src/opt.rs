//! Optional values and map lookups.
//!
//! cir/1 has no `Option`: an optional `T?` of the 0.6.x packages is the
//! record `Opt<T>` of cir/1 §0.7, `present` and `value`. An absent value
//! carries the zero of `T`. The `some_*` and `no_*` functions make them, the
//! `default_*` functions read them as the 0.6.x `default(x, d)` does.
//!
//! cir/1 has no map lookup that tells a missing key, so a lookup is a loop
//! over the map's entries in key order.

use std::collections::BTreeMap;

/// `Number?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptNum {
    pub present: bool,
    pub value: f64,
}

/// `String?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptStr {
    pub present: bool,
    pub value: String,
}

/// `Bool?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptBool {
    pub present: bool,
    pub value: bool,
}

/// `List<Number>?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptListOfNum {
    pub present: bool,
    pub value: Vec<f64>,
}

/// `Map<String, Number>?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptMapOfNum {
    pub present: bool,
    pub value: BTreeMap<String, f64>,
}

/// An int, an unknown int (`present` false), or the error 0.6.x stops with
/// (`error` holds its message, empty otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedInt {
    pub error: String,
    pub present: bool,
    pub value: i64,
}

/// A number or the error 0.6.x stops with (`error` holds its message, empty
/// otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedNum {
    pub error: String,
    pub value: f64,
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

/// A present number.
pub fn some_num(value: f64) -> OptNum {
    OptNum {
        present: true,
        value,
    }
}

/// An absent number.
pub fn no_num() -> OptNum {
    OptNum {
        present: false,
        value: 0.0,
    }
}

/// A present text.
pub fn some_str(value: &str) -> OptStr {
    OptStr {
        present: true,
        value: value.to_string(),
    }
}

/// An absent text.
pub fn no_str() -> OptStr {
    OptStr {
        present: false,
        value: String::new(),
    }
}

/// A present Boolean.
pub fn some_bool(value: bool) -> OptBool {
    OptBool {
        present: true,
        value,
    }
}

/// An absent Boolean.
pub fn no_bool() -> OptBool {
    OptBool {
        present: false,
        value: false,
    }
}

/// A present list of numbers.
pub fn some_nums(value: Vec<f64>) -> OptListOfNum {
    OptListOfNum {
        present: true,
        value,
    }
}

/// An absent list of numbers.
pub fn no_nums() -> OptListOfNum {
    OptListOfNum {
        present: false,
        value: Vec::new(),
    }
}

/// A present map of numbers.
pub fn some_num_map(value: &BTreeMap<String, f64>) -> OptMapOfNum {
    OptMapOfNum {
        present: true,
        value: value.clone(),
    }
}

/// An absent map of numbers.
pub fn no_num_map() -> OptMapOfNum {
    OptMapOfNum {
        present: false,
        value: BTreeMap::new(),
    }
}

/// `default(x, d)` of a number.
pub fn default_num(x: &OptNum, d: f64) -> f64 {
    if x.present { x.value } else { d }
}

/// `default(x, d)` of a text.
pub fn default_str(x: &OptStr, d: &str) -> String {
    if x.present {
        x.value.clone()
    } else {
        d.to_string()
    }
}

/// `default(x, d)` of a Boolean.
pub fn default_bool(x: &OptBool, d: bool) -> bool {
    if x.present { x.value } else { d }
}

/// `default(x, {})` of a map of numbers.
pub fn default_num_map(x: &OptMapOfNum) -> BTreeMap<String, f64> {
    if x.present {
        x.value.clone()
    } else {
        BTreeMap::new()
    }
}

/// `m[key]` of a map of numbers: absent when the map has no such key.
pub fn lookup_num(m: &BTreeMap<String, f64>, key: &str) -> OptNum {
    for (k, v) in m {
        if k == key {
            return some_num(*v);
        }
    }
    no_num()
}

/// `m[key]` of a map of texts: absent when the map has no such key.
pub fn lookup_str(m: &BTreeMap<String, String>, key: &str) -> OptStr {
    for (k, v) in m {
        if k == key {
            return some_str(v);
        }
    }
    no_str()
}

/// `contains(xs, x)` of texts.
pub fn contains_text(xs: &[String], x: &str) -> bool {
    for y in xs {
        if y == x {
            return true;
        }
    }
    false
}

/// `len(set(xs)) == len(xs)` of texts.
pub fn distinct_texts(xs: &[String]) -> bool {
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
