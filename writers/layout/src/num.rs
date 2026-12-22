//! What entaxis:systems/1 computes on numbers and Rust's `f64` does not do the
//! same way.

/// `x` rounded to the nearest integer, halves away from zero (`round(x)`). A
/// number that rounds to zero gives 0, never `f64::round`'s -0, so a snapped
/// coordinate is written `0`.
pub fn round(x: f64) -> f64 {
    x.round() + 0.0
}

/// `sum(xs)`: added from the left, starting at zero.
pub fn sum(xs: &[f64]) -> f64 {
    let mut total = 0.0;
    for x in xs {
        total += *x;
    }
    total
}
