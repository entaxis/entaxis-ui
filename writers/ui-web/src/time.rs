//! How long something took or has run (records/console-design.md D221), as
//! the text of a Time: its two largest units, the smaller one whole. The
//! writer says a time it knows, and the runtime every other (`spanText` in
//! runtime/app.js), by the same rule and held to the same cases
//! (tests/span-cases.json).

/// The text of `ms` milliseconds: of a time that `runs` its whole seconds,
/// which count on one by one; of one that ended also its milliseconds below
/// a second and its tenths below ten.
pub(crate) fn span(ms: u64, runs: bool) -> String {
    let seconds = ms / 1000;
    let tenths = ms / 100 % 10;
    let (minutes, hours) = (seconds / 60, seconds / 3600);
    match ms {
        0..1000 if !runs => format!("{ms} ms"),
        0..10_000 if !runs && tenths > 0 => format!("{seconds}.{tenths} s"),
        ..60_000 => format!("{seconds} s"),
        60_000..3_600_000 => format!("{minutes} min {} s", seconds % 60),
        3_600_000..86_400_000 => format!("{hours} h {} min", minutes % 60),
        _ => format!("{} d {} h", hours / 24, hours % 24),
    }
}

#[cfg(test)]
mod tests {
    use super::span;
    use serde_json::Value as Json;

    /// The one rule of a span, on the cases the runtime holds (`spanText`).
    #[test]
    fn a_span_is_its_two_largest_units() {
        let cases: Vec<Json> = serde_json::from_str(include_str!("../tests/span-cases.json"))
            .expect("the cases are JSON");
        for case in &cases {
            let ms = case["ms"].as_str().expect("the milliseconds");
            let ms: u64 = ms.parse().expect("a natural");
            assert_eq!(span(ms, false), case["took"], "{ms}");
            assert_eq!(span(ms, true), case["runs"], "{ms}");
        }
    }
}
