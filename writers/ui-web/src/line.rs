//! The line of the points of a figure's past (records/console-design.md
//! D219), drawn behind its number: no axis, no legend and no scale. The path
//! and the text of the first, last, lowest and highest value are written
//! here when every point is known, else by the runtime (`linePath` and
//! `drawLine` in runtime/app.js), by the same rule and held to the same
//! cases (tests/line-cases.json).

use serde_json::{Value as Json, json};

/// How many columns the line has, and how many rows: the path's numbers are
/// whole ones of this box, which the style sheet stretches over the tile.
const COLUMNS: f64 = 200.0;
const ROWS: f64 = 1000.0;

/// The largest number a line is drawn of: the difference of two is finite.
const LARGEST: f64 = 1e300;

/// A point: when, and the value it had, none where none was measured.
#[derive(Debug)]
pub(crate) struct Point {
    pub(crate) at: String,
    pub(crate) value: Option<String>,
}

/// A line: its path, and of its values the first, the last, the lowest and
/// the highest as they are written, none when no point has a value.
#[derive(Debug, PartialEq, Eq)]
pub(crate) struct Line {
    pub(crate) path: String,
    pub(crate) past: Option<[String; 4]>,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Kind {
    Number,
    Duration,
    Time,
}

/// The line of `points`: they lie by their time from the left edge to the
/// right one and by their value from the bottom to the top. Equal values lie
/// in the middle, and points of one time at the right edge. A point without
/// a value ends the line, and the next one with a value starts it again; one
/// alone is a dash. Of the points of one column the line keeps the first, the
/// lowest, the highest and the last.
pub(crate) fn line(points: &[Point]) -> Result<Line, String> {
    let mut times: Option<(Kind, &str)> = None;
    let mut values: Option<(Kind, &str)> = None;
    let mut found: Vec<(f64, Option<(f64, &str)>)> = Vec::new();
    for p in points {
        let (kind, at) = measure(&p.at).ok_or_else(|| {
            format!(
                "the point's time {:?} is no number, no duration, no date and no time with its zone",
                p.at
            )
        })?;
        one_kind(&mut times, kind, &p.at, "times")?;
        let value = match &p.value {
            None => None,
            Some(text) => {
                let (kind, value) = measure(text)
                    .filter(|(kind, _)| *kind != Kind::Time)
                    .ok_or_else(|| {
                        format!("the point's value {text:?} is no number and no duration")
                    })?;
                one_kind(&mut values, kind, text, "values")?;
                Some((value, text.as_str()))
            }
        };
        found.push((at, value));
    }
    found.sort_by(|a, b| a.0.partial_cmp(&b.0).expect("a time is a number"));
    let known: Vec<(f64, &str)> = found.iter().filter_map(|(_, v)| *v).collect();
    let (Some(first), Some(last)) = (known.first(), known.last()) else {
        return Ok(Line {
            path: String::new(),
            past: None,
        });
    };
    let lowest = known
        .iter()
        .fold(first, |l, v| if v.0 < l.0 { v } else { l });
    let highest = known
        .iter()
        .fold(first, |h, v| if v.0 > h.0 { v } else { h });
    let (start, end) = (found[0].0, found[found.len() - 1].0);
    let column = |at: f64| {
        if end > start {
            ((at - start) / (end - start) * COLUMNS).round()
        } else {
            COLUMNS
        }
    };
    let row = |value: f64| {
        if highest.0 > lowest.0 {
            ROWS - ((value - lowest.0) / (highest.0 - lowest.0) * ROWS).round()
        } else {
            ROWS / 2.0
        }
    };
    let mut path = String::new();
    for run in found.split(|(_, v)| v.is_none()) {
        let places: Vec<(f64, f64)> = run
            .iter()
            .filter_map(|(at, v)| v.map(|(value, _)| (column(*at), row(value))))
            .collect();
        path.push_str(&drawn(&places));
    }
    Ok(Line {
        path,
        past: Some([first.1, last.1, lowest.1, highest.1].map(str::to_string)),
    })
}

/// The path of places one after the other without a gap.
fn drawn(places: &[(f64, f64)]) -> String {
    let mut kept: Vec<(f64, f64)> = Vec::new();
    for column in places.chunk_by(|a, b| a.0 == b.0) {
        let at = |better: fn(f64, f64) -> bool| {
            (1..column.len()).fold(0, |b, i| {
                if better(column[i].1, column[b].1) {
                    i
                } else {
                    b
                }
            })
        };
        let mut of = [0, at(|a, b| a < b), at(|a, b| a > b), column.len() - 1];
        of.sort_unstable();
        for i in of {
            if kept.last() != Some(&column[i]) {
                kept.push(column[i]);
            }
        }
    }
    match kept.as_slice() {
        [] => String::new(),
        // A dash inside the box: a place alone has no length to see.
        [(x, y)] => format!("M{} {y}h6", (x - 3.0).clamp(0.0, 194.0)),
        [(x, y), rest @ ..] => {
            let mut path = format!("M{x} {y}");
            for (x, y) in rest {
                path.push_str(&format!("L{x} {y}"));
            }
            path
        }
    }
}

/// Holds the texts of a list, its `what`, to one kind.
fn one_kind<'t>(
    seen: &mut Option<(Kind, &'t str)>,
    kind: Kind,
    text: &'t str,
    what: &str,
) -> Result<(), String> {
    match seen {
        Some((k, first)) if *k != kind => Err(format!(
            "the points' {what} {first:?} and {text:?} are of two kinds"
        )),
        Some(_) => Ok(()),
        None => {
            *seen = Some((kind, text));
            Ok(())
        }
    }
}

/// What a text measures: a number, a duration in milliseconds or a date or
/// a time in seconds; none for any other text.
fn measure(text: &str) -> Option<(Kind, f64)> {
    if let Some(seconds) = time(text) {
        return Some((Kind::Time, seconds));
    }
    let (kind, numeral, unit) = if let Some(t) = text.strip_suffix("ms") {
        (Kind::Duration, t, 1.0)
    } else if let Some(t) = text.strip_suffix('s') {
        (Kind::Duration, t, 1000.0)
    } else {
        (Kind::Number, text, 1.0)
    };
    let n = numeral_value(numeral)? * unit;
    (n.abs() <= LARGEST).then_some((kind, n))
}

fn digits(text: &str) -> bool {
    !text.is_empty() && text.bytes().all(|b| b.is_ascii_digit())
}

/// The number a numeral writes: digits, optionally a sign before them, a
/// point and digits after them, and a power of ten.
fn numeral_value(text: &str) -> Option<f64> {
    let unsigned = text.strip_prefix('-').unwrap_or(text);
    let (number, power) = match unsigned.split_once(['e', 'E']) {
        Some((n, p)) => (n, Some(p.strip_prefix(['+', '-']).unwrap_or(p))),
        None => (unsigned, None),
    };
    let (whole, fraction) = match number.split_once('.') {
        Some((w, f)) => (w, Some(f)),
        None => (number, None),
    };
    let written = digits(whole) && fraction.is_none_or(digits) && power.is_none_or(digits);
    written.then(|| text.parse().ok()).flatten()
}

/// The seconds of a date, `2026-12-23`, or of a time with its zone,
/// `2026-12-23T20:00:00Z` (RFC 3339), from the start of the calendar.
fn time(text: &str) -> Option<f64> {
    let (date, clock) = match text.split_once('T') {
        Some((d, c)) => (d, Some(c)),
        None => (text, None),
    };
    let day = day(date)? as f64 * 86_400.0;
    let Some(clock) = clock else {
        return Some(day);
    };
    let (clock, east) = if let Some(c) = clock.strip_suffix('Z') {
        (c, 0)
    } else {
        let at = clock.rfind(['+', '-'])?;
        let (hours, minutes) = clock[at + 1..].split_once(':')?;
        let ahead = part(hours, 2, 0, 23)? * 60 + part(minutes, 2, 0, 59)?;
        let sign = if clock[at..].starts_with('-') { -1 } else { 1 };
        (&clock[..at], sign * ahead)
    };
    let mut parts = clock.splitn(3, ':');
    let hours = part(parts.next()?, 2, 0, 23)?;
    let minutes = part(parts.next()?, 2, 0, 59)?;
    let seconds = parts.next()?;
    let (whole, fraction) = match seconds.split_once('.') {
        Some((w, f)) => (w, Some(f)),
        None => (seconds, None),
    };
    part(whole, 2, 0, 59)?;
    if !fraction.is_none_or(digits) {
        return None;
    }
    let seconds: f64 = seconds.parse().ok()?;
    Some(day + ((hours * 60 + minutes - east) * 60) as f64 + seconds)
}

/// The number of `length` digits `text` writes, from `least` to `most`.
fn part(text: &str, length: usize, least: i64, most: i64) -> Option<i64> {
    let n = (text.len() == length && digits(text)).then(|| text.parse().ok())??;
    (least..=most).contains(&n).then_some(n)
}

/// The number of the day `text`, `2026-12-23`, in the Gregorian calendar.
fn day(text: &str) -> Option<i64> {
    let mut parts = text.splitn(3, '-');
    let year = part(parts.next()?, 4, 0, 9999)?;
    let month = part(parts.next()?, 2, 1, 12)?;
    let leap = year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
    let long = match month {
        2 if leap => 29,
        2 => 28,
        4 | 6 | 9 | 11 => 30,
        _ => 31,
    };
    let day = part(parts.next()?, 2, 1, long)?;
    // The year starts in March, so a leap day is its last one.
    let (y, m) = if month > 2 {
        (year, month - 3)
    } else {
        (year - 1, month + 9)
    };
    let leaps = y.div_euclid(4) - y.div_euclid(100) + y.div_euclid(400);
    Some(y * 365 + leaps + (153 * m + 2) / 5 + day)
}

/// The staged picture of a line of the path `path`, which an assistive
/// technology skips: the text of the element around it says what it shows.
pub(crate) fn picture(path: &str) -> Json {
    json!({
        "el": "svg",
        "a": {
            "viewBox": format!("0 0 {COLUMNS} {ROWS}"), "preserveAspectRatio": "none",
            "aria-hidden": "true",
        },
        "c": [{ "el": "path", "a": { "d": path } }],
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn points(given: &Json) -> Vec<Point> {
        given
            .as_array()
            .expect("a list of points")
            .iter()
            .map(|p| Point {
                at: p[0].as_str().expect("a time").into(),
                value: p[1].as_str().map(str::to_string),
            })
            .collect()
    }

    /// The one rule of a line, on the cases the runtime's node test holds
    /// (`linePath`).
    #[test]
    fn a_line_is_drawn_of_its_points() {
        let cases: Vec<Json> = serde_json::from_str(include_str!("../tests/line-cases.json"))
            .expect("the cases are JSON");
        for case in &cases {
            let name = &case["name"];
            match line(&points(&case["points"])) {
                Ok(l) => {
                    assert_eq!(json!(l.path), case["path"], "{name}");
                    assert_eq!(json!(l.past), case["past"], "{name}");
                }
                Err(why) => assert_eq!(json!(why), case["error"], "{name}"),
            }
        }
    }

    /// A thousand points in a small tile: at most four of each column, the
    /// same path as the runtime's, by its length and its ends.
    #[test]
    fn a_thousand_points_are_a_short_path() {
        let many: Vec<Point> = (0..1000)
            .map(|i| Point {
                at: i.to_string(),
                value: Some((i * 7919 % 1000).to_string()),
            })
            .collect();
        let l = line(&many).expect("a line");
        assert!(l.path.matches(['M', 'L']).count() <= 804, "{}", l.path);
        assert_eq!(l.past, Some(["0", "81", "0", "999"].map(str::to_string)));
        assert!(l.path.starts_with("M0 1000"), "{}", l.path);
        assert!(l.path.ends_with("L200 919"), "{}", l.path);
    }
}
