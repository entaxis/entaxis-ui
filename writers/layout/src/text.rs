//! Texts without `char`: `lower`, `trim` and `parse_number` as
//! entaxis:systems/1 has them, made of slices at character boundaries and
//! comparisons of texts.
//!
//! A character's byte length is found by comparing the rest of the text with
//! the first characters of two, three and four bytes: UTF-8 orders texts as
//! their code points, so no slice ever splits a character.

use crate::case::{is_cased, is_skipped, lower_char};
use crate::decimal::nearest;

/// What `parse_number` gives: absent, an integer kept exactly (`integer`,
/// `int_value`), or a binary64 number. `value` is the binary64 value in both
/// cases.
#[derive(Clone, Debug, PartialEq)]
pub struct ParsedNumber {
    pub present: bool,
    pub integer: bool,
    pub int_value: i64,
    pub value: f64,
}

/// No number.
fn absent() -> ParsedNumber {
    ParsedNumber {
        present: false,
        integer: false,
        int_value: 0,
        value: 0.0,
    }
}

/// An integer.
fn integer(v: i64) -> ParsedNumber {
    ParsedNumber {
        present: true,
        integer: true,
        int_value: v,
        value: v as f64,
    }
}

/// A binary64 number, absent when the decimal lies beyond its range.
fn float(digits: &[i64], exp10: i64, negative: bool) -> ParsedNumber {
    let r = nearest(digits, exp10);
    if !r.present {
        return absent();
    }
    let mut v = r.value;
    if negative && v != 0.0 {
        v = -v;
    }
    ParsedNumber {
        present: true,
        integer: false,
        int_value: 0,
        value: v,
    }
}

/// The byte length of the character that starts at byte `i` of `s`.
pub fn char_len(s: &str, i: i64) -> i64 {
    let rest = &s[i as usize..];
    if rest < "\u{80}" {
        1
    } else if rest < "\u{800}" {
        2
    } else if rest < "\u{10000}" {
        3
    } else {
        4
    }
}

/// The character that starts at byte `i` of `s`, as a text.
pub fn char_at(s: &str, i: i64) -> String {
    let n = char_len(s, i);
    s[i as usize..(i + n) as usize].to_string()
}

/// The characters of `s`, in order.
pub fn chars(s: &str) -> Vec<String> {
    let n = s.len() as i64;
    let mut out = Vec::new();
    let mut i = 0;
    while i < n {
        let c = char_at(s, i);
        i += c.len() as i64;
        out.push(c);
    }
    out
}

/// The offset of the one-byte text `c` in the ASCII text `set`, or -1.
fn index_in(c: &str, set: &str) -> i64 {
    let n = set.len() as i64;
    for j in 0..n {
        if &set[j as usize..(j + 1) as usize] == c {
            return j;
        }
    }
    -1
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
    let cs = chars(s);
    let n = cs.len() as i64;
    let mut out = String::new();
    for k in 0..n {
        let c = &cs[k as usize];
        if c == "\u{3a3}" {
            if final_sigma(&cs, k) {
                out += "\u{3c2}";
            } else {
                out += "\u{3c3}";
            }
        } else {
            out += &lower_char(c);
        }
    }
    out
}

/// Whether the character `c` is white space (Unicode `White_Space`).
pub fn is_space(c: &str) -> bool {
    (c >= "\t" && c <= "\r")
        || c == " "
        || c == "\u{85}"
        || c == "\u{A0}"
        || c == "\u{1680}"
        || (c >= "\u{2000}" && c <= "\u{200A}")
        || c == "\u{2028}"
        || c == "\u{2029}"
        || c == "\u{202F}"
        || c == "\u{205F}"
        || c == "\u{3000}"
}

/// `trim(s)`: `s` without white space at its start and end.
pub fn trim(s: &str) -> String {
    let n = s.len() as i64;
    let mut i = 0;
    let mut start = n;
    let mut end = 0;
    while i < n {
        let c = char_at(s, i);
        let next = i + c.len() as i64;
        if !is_space(&c) {
            if start == n {
                start = i;
            }
            end = next;
        }
        i = next;
    }
    if start >= end {
        return String::new();
    }
    s[start as usize..end as usize].to_string()
}

/// The value of a decimal digit, or -1.
fn decimal_digit(c: &str) -> i64 {
    if c.len() != 1 {
        return -1;
    }
    index_in(c, "0123456789")
}

/// The value of a digit of `base` (2 or 16, either letter case), or -1.
fn radix_digit(c: &str, base: i64) -> i64 {
    if c.len() != 1 {
        return -1;
    }
    let d = index_in(&lower_char(c), "0123456789abcdef");
    if d >= base { -1 } else { d }
}

/// The digits after a `0x` or `0b` prefix, `_` between them allowed: an
/// integer up to 2^63 - 1, absent beyond it, as in 0.6.x.
fn parse_radix(t: &str, base: i64) -> ParsedNumber {
    let n = t.len() as i64;
    let mut i = 2;
    let mut digits = 0;
    let mut v: i64 = 0;
    while i < n {
        let c = char_at(t, i);
        i += c.len() as i64;
        if c == "_" {
            continue;
        }
        let d = radix_digit(&c, base);
        if d < 0 || v > (9223372036854775807 - d) / base {
            return absent();
        }
        v = v * base + d;
        digits += 1;
    }
    if digits == 0 { absent() } else { integer(v) }
}

/// A decimal: a sign, digits with an optional point, an optional exponent.
/// Digits alone make an integer, kept exactly within 64 bits (0.6.x's Int);
/// any other decimal, or an integer beyond 64 bits, is the nearest binary64
/// number, absent beyond its range.
fn parse_decimal(t: &str) -> ParsedNumber {
    let n = t.len() as i64;
    let mut i = 0;
    let mut negative = false;
    let sign = char_at(t, 0);
    if sign == "-" || sign == "+" {
        negative = sign == "-";
        i = 1;
    }
    let mut digits = Vec::new();
    let mut fraction = 0;
    let mut point = false;
    let mut exponent = false;
    while i < n {
        let d = decimal_digit(&char_at(t, i));
        if d < 0 {
            break;
        }
        digits.push(d);
        i += 1;
    }
    if i < n && char_at(t, i) == "." {
        point = true;
        i += 1;
        while i < n {
            let d = decimal_digit(&char_at(t, i));
            if d < 0 {
                break;
            }
            digits.push(d);
            fraction += 1;
            i += 1;
        }
    }
    if digits.is_empty() {
        return absent();
    }
    let mut power: i64 = 0;
    if i < n {
        let e = char_at(t, i);
        if e == "e" || e == "E" {
            exponent = true;
            i += 1;
            let mut down = false;
            if i < n {
                let s = char_at(t, i);
                if s == "-" || s == "+" {
                    down = s == "-";
                    i += 1;
                }
            }
            let mut count = 0;
            while i < n {
                let d = decimal_digit(&char_at(t, i));
                if d < 0 {
                    break;
                }
                i += 1;
                count += 1;
                if power < 100000000 {
                    power = power * 10 + d;
                }
            }
            if count == 0 {
                return absent();
            }
            if down {
                power = -power;
            }
        }
    }
    if i < n {
        return absent();
    }
    if !point && !exponent {
        let mut v: i64 = 0;
        let mut fits = true;
        for d in &digits {
            if negative {
                if v < (-9223372036854775807 - 1 + *d) / 10 {
                    fits = false;
                    break;
                }
                v = v * 10 - *d;
            } else {
                if v > (9223372036854775807 - *d) / 10 {
                    fits = false;
                    break;
                }
                v = v * 10 + *d;
            }
        }
        if fits {
            return integer(v);
        }
    }
    float(&digits, power - fraction, negative)
}

/// `parse_number(s)`: the number the text holds after trimming white space
/// (decimal, `0x` hexadecimal or `0b` binary, `_` allowed in the last two),
/// or absent.
pub fn parse_number(s: &str) -> ParsedNumber {
    let t = trim(s);
    let n = t.len() as i64;
    if n == 0 {
        return absent();
    }
    if char_at(&t, 0) == "0" && n >= 2 {
        let c = char_at(&t, 1);
        if c == "x" || c == "X" {
            return parse_radix(&t, 16);
        }
        if c == "b" || c == "B" {
            return parse_radix(&t, 2);
        }
    }
    parse_decimal(&t)
}
