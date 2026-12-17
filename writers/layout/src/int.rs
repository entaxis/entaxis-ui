//! Int arithmetic exact within 64 bits (org decision P-L2).
//!
//! Every step of an Int expression is checked with comparisons before it is
//! taken. A step whose result would leave `i64` is refused: the first refusal
//! goes into the caller's error text as `<function>(): Int overflow in <a>
//! <op> <b>`, the step yields 0, and the caller returns the error instead of
//! a value. Nothing wraps and nothing panics.

use crate::num;

/// The greatest Int.
pub const INT_MAX: i64 = 9223372036854775807;

/// The least Int.
pub const INT_MIN: i64 = -9223372036854775808;

/// Record `text` as the refusal of function `f`, unless one is recorded.
pub fn refuse(err: &mut String, f: &str, text: &str) {
    if (*err).is_empty() {
        *err = format!("{}(): {}", f, text);
    }
}

/// Record the error of a function `f` called: `<f>(): <error>`.
pub fn nested(err: &mut String, f: &str, error: &str) {
    if (*err).is_empty() && !error.is_empty() {
        *err = format!("{}(): {}", f, error);
    }
}

/// `a + b`.
pub fn add(err: &mut String, f: &str, a: i64, b: i64) -> i64 {
    if (b > 0 && a > INT_MAX - b) || (b < 0 && a < INT_MIN - b) {
        refuse(err, f, &format!("Int overflow in {} + {}", a, b));
        return 0;
    }
    a + b
}

/// `a - b`.
pub fn sub(err: &mut String, f: &str, a: i64, b: i64) -> i64 {
    if (b < 0 && a > INT_MAX + b) || (b > 0 && a < INT_MIN + b) {
        refuse(err, f, &format!("Int overflow in {} - {}", a, b));
        return 0;
    }
    a - b
}

/// `a * b`. Each bound divides by a positive operand, or by a negative one
/// when both are negative, so no check overflows itself.
pub fn mul(err: &mut String, f: &str, a: i64, b: i64) -> i64 {
    let over = if a == 0 || b == 0 {
        false
    } else if a > 0 {
        if b > 0 {
            a > INT_MAX / b
        } else {
            b < INT_MIN / a
        }
    } else if b > 0 {
        a < INT_MIN / b
    } else {
        b < INT_MAX / a
    };
    if over {
        refuse(err, f, &format!("Int overflow in {} * {}", a, b));
        return 0;
    }
    a * b
}

/// Whether the number `x` lies within the Int range.
fn fits(x: f64) -> bool {
    x >= -9223372036854775808.0 && x < 9223372036854775808.0
}

/// `floor(a / b)`, the division a float division as in 0.6.x, for `b` other
/// than 0; refused when the result leaves the Int range.
pub fn floor_div(err: &mut String, f: &str, a: i64, b: i64) -> i64 {
    let q = num::floor(a as f64 / b as f64);
    if !fits(q) {
        refuse(err, f, &format!("Int overflow in floor({} / {})", a, b));
        return 0;
    }
    q as i64
}

/// `ceil(a / b)`, as `floor_div`.
pub fn ceil_div(err: &mut String, f: &str, a: i64, b: i64) -> i64 {
    let q = num::ceil(a as f64 / b as f64);
    if !fits(q) {
        refuse(err, f, &format!("Int overflow in ceil({} / {})", a, b));
        return 0;
    }
    q as i64
}

/// `ceil(x)` of a number made of the Int `a`, named `text` in a refusal.
pub fn ceil_of(err: &mut String, f: &str, x: f64, text: &str) -> i64 {
    let q = num::ceil(x);
    if !fits(q) {
        refuse(err, f, &format!("Int overflow in ceil({})", text));
        return 0;
    }
    q as i64
}
