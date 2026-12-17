//! Texts without `char`: `lower`, `trim` and `parse_number` as
//! entaxis:systems/1 has them, made of slices at character boundaries and
//! comparisons of texts.
//!
//! A character's byte length is found by comparing the rest of the text with
//! the first characters of two, three and four bytes: UTF-8 orders texts as
//! their code points, so no slice ever splits a character.

use crate::opt::{OptNum, no_num, some_num};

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

/// One character in lower case. Of the characters outside ASCII only the
/// Kelvin sign lowers to ASCII (`k`); every other one is kept.
fn lower_char(c: &str) -> String {
    if c.len() == 1 {
        let j = index_in(c, "ABCDEFGHIJKLMNOPQRSTUVWXYZ");
        if j >= 0 {
            return "abcdefghijklmnopqrstuvwxyz"[j as usize..(j + 1) as usize].to_string();
        }
        return c.to_string();
    }
    if c == "\u{212A}" {
        return "k".to_string();
    }
    c.to_string()
}

/// `lower(s)` for the texts the packages lower (layout kinds): ASCII letters
/// and the Kelvin sign. Other characters outside ASCII are kept as they are.
pub fn lower(s: &str) -> String {
    let n = s.len() as i64;
    let mut out = String::new();
    let mut i = 0;
    while i < n {
        let c = char_at(s, i);
        i += c.len() as i64;
        out += &lower_char(&c);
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

/// 10^k, exact up to 10^22.
fn pow10(k: i64) -> f64 {
    let mut p = 1.0;
    for _ in 0..k {
        p *= 10.0;
    }
    p
}

/// The digits after a `0x` or `0b` prefix; `_` may stand between them.
fn parse_radix(t: &str, base: i64) -> OptNum {
    let n = t.len() as i64;
    let mut i = 2;
    let mut digits = 0;
    let mut v = 0.0;
    while i < n {
        let c = char_at(t, i);
        i += c.len() as i64;
        if c == "_" {
            continue;
        }
        let d = radix_digit(&c, base);
        if d < 0 {
            return no_num();
        }
        v = v * (base as f64) + (d as f64);
        digits += 1;
    }
    if digits == 0 { no_num() } else { some_num(v) }
}

/// A decimal: a sign, digits with an optional point, an optional exponent.
///
/// The value is the nearest binary64 number when the digits make an integer
/// below 2^53 and the decimal exponent is at most 22 in magnitude (one exact
/// operand and one rounding); beyond that the digits and the scaling by
/// powers of ten may round more than once. A value beyond the binary64 range
/// is absent, as in 0.6.x.
fn parse_decimal(t: &str) -> OptNum {
    let n = t.len() as i64;
    let mut i = 0;
    let mut negative = false;
    let sign = char_at(t, 0);
    if sign == "-" || sign == "+" {
        negative = sign == "-";
        i = 1;
    }
    let mut m: i64 = 0;
    let mut exp10: i64 = 0;
    let mut digits = 0;
    while i < n {
        let d = decimal_digit(&char_at(t, i));
        if d < 0 {
            break;
        }
        i += 1;
        digits += 1;
        if m < 100000000000000000 {
            m = m * 10 + d;
        } else {
            exp10 += 1;
        }
    }
    if i < n && char_at(t, i) == "." {
        i += 1;
        while i < n {
            let d = decimal_digit(&char_at(t, i));
            if d < 0 {
                break;
            }
            i += 1;
            digits += 1;
            if m < 100000000000000000 {
                m = m * 10 + d;
                exp10 -= 1;
            }
        }
    }
    if digits == 0 {
        return no_num();
    }
    if i < n {
        let e = char_at(t, i);
        if e == "e" || e == "E" {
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
            let mut power: i64 = 0;
            while i < n {
                let d = decimal_digit(&char_at(t, i));
                if d < 0 {
                    break;
                }
                i += 1;
                count += 1;
                if power < 100000 {
                    power = power * 10 + d;
                }
            }
            if count == 0 {
                return no_num();
            }
            if down {
                exp10 -= power;
            } else {
                exp10 += power;
            }
        }
    }
    if i < n {
        return no_num();
    }
    let mut v = 0.0;
    if m != 0 {
        v = m as f64;
        let mut k = exp10;
        while k > 22 && v <= 1.7976931348623157e308 {
            v *= 1e22;
            k -= 22;
        }
        while k < -22 && v > 0.0 {
            v /= 1e22;
            k += 22;
        }
        if k < 0 {
            v /= pow10(-k);
        } else {
            v *= pow10(k);
        }
    }
    if v > 1.7976931348623157e308 {
        return no_num();
    }
    if negative && v != 0.0 {
        v = -v;
    }
    some_num(v)
}

/// `parse_number(s)`: the number the text holds after trimming white space
/// (decimal, `0x` hexadecimal or `0b` binary, `_` allowed in the last two),
/// or absent.
pub fn parse_number(s: &str) -> OptNum {
    let t = trim(s);
    let n = t.len() as i64;
    if n == 0 {
        return no_num();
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
