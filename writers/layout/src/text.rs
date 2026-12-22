//! `lower` and `parse_number` as entaxis:systems/1 has them.
//!
//! `lower` reads the tables of [`crate::case`]: cir-read-rust reads neither
//! `str::to_lowercase` nor the methods of `char` that need Unicode's case
//! tables (cir `docs/cir.md` §6.4).

use crate::case::{is_cased, is_skipped, lower_char};
use crate::int::{INT_MAX, INT_MIN};

/// What `parse_number` gives: the binary64 number, and the integer the text
/// holds, kept exactly, when it is one within 64 bits (0.6.x's Int).
#[derive(Clone, Debug, PartialEq)]
pub struct ParsedNumber {
    pub int: Option<i64>,
    pub value: f64,
}

/// Whether the capital sigma at `k` ends a word (Unicode Final_Sigma): a cased
/// character comes before it and none after it, skipping case-ignorable ones.
fn final_sigma(cs: &[String], k: i64) -> bool {
    let n = cs.len() as i64;
    let mut j = k - 1;
    while j >= 0 && is_skipped(&cs[j as usize]) {
        j -= 1;
    }
    if j < 0 || !is_cased(&cs[j as usize]) {
        return false;
    }
    j = k + 1;
    while j < n && is_skipped(&cs[j as usize]) {
        j += 1;
    }
    j >= n || !is_cased(&cs[j as usize])
}

/// `lower(s)`: `s` in lower case by the Unicode case mappings, a capital sigma
/// that ends a word as `ς`.
pub fn lower(s: &str) -> String {
    let cs: Vec<String> = s.chars().map(|c| c.to_string()).collect();
    let n = cs.len() as i64;
    let mut out = String::new();
    for k in 0..n {
        let c = &cs[k as usize];
        if c == "\u{3a3}" {
            out.push(if final_sigma(&cs, k) {
                '\u{3c2}'
            } else {
                '\u{3c3}'
            });
        } else {
            out += &lower_char(c);
        }
    }
    out
}

/// The digits after a `0x` or `0b` prefix, `_` between them allowed: an
/// integer up to 2^63 - 1, absent beyond it, as in 0.6.x.
fn parse_radix(digits: &str, base: i64) -> Option<ParsedNumber> {
    let mut count = 0;
    let mut v: i64 = 0;
    for c in digits.chars() {
        if c == '_' {
            continue;
        }
        let digit = if base == 2 {
            c.to_digit(2)
        } else {
            c.to_digit(16)
        };
        let d = match digit {
            Some(d) => d as i64,
            None => return None,
        };
        if v > (INT_MAX - d) / base {
            return None;
        }
        v = v * base + d;
        count += 1;
    }
    if count == 0 {
        return None;
    }
    Some(ParsedNumber {
        int: Some(v),
        value: v as f64,
    })
}

/// The integer a decimal holds when it is a sign and digits alone, within 64
/// bits.
fn decimal_int(t: &str) -> Option<i64> {
    let negative = t.starts_with('-');
    let mut v: i64 = 0;
    for c in t.chars() {
        if c == '-' || c == '+' {
            continue;
        }
        let d = match c.to_digit(10) {
            Some(d) => d as i64,
            None => return None,
        };
        if negative {
            if v < (INT_MIN + d) / 10 {
                return None;
            }
            v = v * 10 - d;
        } else {
            if v > (INT_MAX - d) / 10 {
                return None;
            }
            v = v * 10 + d;
        }
    }
    Some(v)
}

/// A decimal: a sign, digits with an optional point, an optional exponent.
/// Digits alone make an integer, kept exactly within 64 bits; any other
/// decimal, or an integer beyond 64 bits, is the nearest binary64 number,
/// absent beyond its range. Rust's `f64` reads `inf` and `nan` too, which are
/// no numbers here, and a negative zero, which is 0.
fn parse_decimal(t: &str) -> Option<ParsedNumber> {
    let written = t
        .chars()
        .all(|c| c.is_ascii_digit() || c == '.' || c == '+' || c == '-' || c == 'e' || c == 'E');
    let parsed = t.parse::<f64>().ok();
    let value = match parsed {
        Some(v) => v + 0.0,
        None => return None,
    };
    if !written || !value.is_finite() {
        return None;
    }
    Some(match decimal_int(t) {
        Some(v) => ParsedNumber {
            int: Some(v),
            value: v as f64,
        },
        None => ParsedNumber { int: None, value },
    })
}

/// `parse_number(s)`: the number the text holds after trimming white space
/// (decimal, `0x` hexadecimal or `0b` binary, `_` allowed in the last two),
/// or absent.
pub fn parse_number(s: &str) -> Option<ParsedNumber> {
    let t = s.trim();
    if t.starts_with("0x") || t.starts_with("0X") {
        parse_radix(&t[2..], 16)
    } else if t.starts_with("0b") || t.starts_with("0B") {
        parse_radix(&t[2..], 2)
    } else {
        parse_decimal(t)
    }
}
