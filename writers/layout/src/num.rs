//! Elementary mathematics on numbers, as entaxis:systems/1 computes it on
//! binary64 floats.
//!
//! cir/1 has `+ - * /`, comparisons and the conversions `int` (towards zero)
//! and `float64`, but no `floor`, `ceil`, `round` or `sqrt`; these functions
//! make them of those nodes, so every target computes the same bits.

use crate::opt::CheckedNum;

/// The least of two numbers (`min(a, b)`).
pub fn min(a: f64, b: f64) -> f64 {
    if b < a { b } else { a }
}

/// The greatest of two numbers (`max(a, b)`).
pub fn max(a: f64, b: f64) -> f64 {
    if b > a { b } else { a }
}

/// The absolute value (`abs(x)`).
pub fn abs(x: f64) -> f64 {
    if x < 0.0 { -x } else { x }
}

/// `x` without its fraction, towards zero. From 2^52 on every binary64
/// number is an integer.
pub fn trunc(x: f64) -> f64 {
    if !(abs(x) < 4503599627370496.0) {
        return x;
    }
    (x as i64) as f64
}

/// The greatest integer not above `x` (`floor(x)`).
pub fn floor(x: f64) -> f64 {
    let t = trunc(x);
    if t > x { t - 1.0 } else { t }
}

/// The least integer not below `x` (`ceil(x)`).
pub fn ceil(x: f64) -> f64 {
    let t = trunc(x);
    if t < x { t + 1.0 } else { t }
}

/// `x` rounded to the nearest integer, halves away from zero (`round(x)`).
/// The fraction `x - trunc(x)` is exact.
pub fn round(x: f64) -> f64 {
    let t = trunc(x);
    let f = x - t;
    if f >= 0.5 {
        t + 1.0
    } else if f <= -0.5 {
        t - 1.0
    } else {
        t
    }
}

/// The square root of `x` (`sqrt(x)`); a negative `x` is 0.6.x's error
/// `sqrt(): argument must not be negative`.
///
/// Newton's iteration from above, after scaling by powers of four, then one
/// correction with the exact residual `x - r*r` (Dekker's product): the
/// result is the binary64 number nearest the root, and exact for squares.
pub fn sqrt(x: f64) -> CheckedNum {
    if x < 0.0 {
        return CheckedNum {
            error: "sqrt(): argument must not be negative".to_string(),
            value: 0.0,
        };
    }
    if x == 0.0 {
        return CheckedNum {
            error: String::new(),
            value: 0.0,
        };
    }
    if !(x > 0.0) || x > 1.7976931348623157e308 {
        return CheckedNum {
            error: String::new(),
            value: x,
        };
    }
    let mut y = x;
    let mut scale = 1.0;
    while y >= 4.0 {
        y /= 4.0;
        scale *= 2.0;
    }
    while y < 0.25 {
        y *= 4.0;
        scale /= 2.0;
    }
    let mut r = 2.0 * scale;
    loop {
        let next = (r + x / r) * 0.5;
        if next >= r {
            break;
        }
        r = next;
    }
    let c = 134217729.0 * r;
    let hi = c - (c - r);
    let lo = r - hi;
    let p = r * r;
    let e = ((hi * hi - p) + 2.0 * hi * lo) + lo * lo;
    let residual = (x - p) - e;
    CheckedNum {
        error: String::new(),
        value: r + residual / (2.0 * r),
    }
}

/// `sum(xs)`: added from the left, starting at zero.
pub fn sum(xs: &[f64]) -> f64 {
    let mut total = 0.0;
    for x in xs {
        total += *x;
    }
    total
}
