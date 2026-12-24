//! `parse_number` as entaxis:systems/1 has it.

use crate::int::{INT_MAX, INT_MIN};

/// What `parse_number` gives: the binary64 number, and the integer the text
/// holds, kept exactly, when it is one within 64 bits (0.6.x's Int).
#[derive(Clone, Debug, PartialEq)]
pub struct ParsedNumber {
    pub int: Option<i64>,
    pub value: f64,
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
        let d = digit? as i64;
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
        let d = c.to_digit(10)? as i64;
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
    let value = t.parse::<f64>().ok()? + 0.0;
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
