//! The ring of a list of parts (records/console-design.md D181): each part
//! an arc as long as its value's share of the sum of the values, the sum in
//! the middle, and the parts as a list of label and value beside it, which
//! is what an assistive technology reads. The arcs and the sum are written
//! here when every value is known, else by the runtime (`ringArcs`,
//! `ringTotal` and `drawRing` in runtime/app.js) once it fills the list. A strip
//! (D238) is the same drawing along one bar.

use serde_json::{Value as Json, json};

use crate::compile::decimal_units;

/// How the parts of a whole are drawn: around their sum, or along one bar.
#[derive(Clone, Copy)]
pub(crate) enum Shape {
    Ring,
    Strip,
}

impl Shape {
    /// The attributes of the chart. A ring is 100 units wide and high; a strip
    /// is 100 units long and as wide and high as its style sheet says.
    fn chart(self) -> Json {
        match self {
            Shape::Ring => json!({
                "class": "ui-ring-chart", "viewBox": "0 0 100 100", "aria-hidden": "true",
            }),
            Shape::Strip => json!({
                "class": "ui-ring-chart", "viewBox": "0 0 100 1", "preserveAspectRatio": "none",
                "aria-hidden": "true",
            }),
        }
    }

    /// The track or an arc of the class `class`, from the start of the drawing
    /// to its end: a ring starts at its top.
    fn mark(self, class: &str) -> Json {
        match self {
            Shape::Ring => json!({ "el": "circle", "a": {
                "class": class, "cx": "50", "cy": "50", "r": "42", "stroke-width": "14",
                "transform": "rotate(-90 50 50)",
            } }),
            Shape::Strip => json!({ "el": "path", "a": {
                "class": class, "d": "M0 .5H100", "stroke-width": "1",
            } }),
        }
    }
}

/// The arc of a part on a ring of length 100: where it starts and how long
/// it is, each a number with two digits after the point.
#[derive(Debug, PartialEq, Eq)]
pub(crate) struct Arc {
    start: String,
    length: String,
}

/// The arcs of parts of the values `values`, in billionths, in their order
/// from the top of the ring: an arc ends where the values up to its own end,
/// their share of the sum rounded down to hundredths, and starts where the
/// one before it ends, so the arcs of a ring fill it; each is empty when the
/// sum is 0.
pub(crate) fn arcs(values: &[u128]) -> Vec<Arc> {
    let total: u128 = values.iter().sum();
    let mut sum = 0;
    let mut from = 0;
    values
        .iter()
        .map(|v| {
            sum += v;
            let to = (sum * 10_000).checked_div(total).unwrap_or(0);
            let arc = Arc {
                start: hundredths(from),
                length: hundredths(to - from),
            };
            from = to;
            arc
        })
        .collect()
}

fn hundredths(n: u128) -> String {
    format!("{}.{:02}", n / 100, n % 100)
}

/// The sum of `values`, in billionths, as a number is written: its digits,
/// then a point and the digits after it without trailing zeros where it has
/// any.
pub(crate) fn total(values: &[u128]) -> String {
    let sum: u128 = values.iter().sum();
    let (whole, fraction) = (sum / 1_000_000_000, sum % 1_000_000_000);
    if fraction == 0 {
        return whole.to_string();
    }
    format!("{whole}.{fraction:09}")
        .trim_end_matches('0')
        .into()
}

/// The staged nodes of a ring of the staged parts `parts`, named `label`:
/// the figure drawn as `shape`, its track, its arcs and the sum, and the list of the parts;
/// and whether every part is known, so that the arcs and the sum stand in
/// them. The refusal of a value names it.
pub(crate) fn nodes(
    parts: Vec<Json>,
    label: Json,
    shape: Shape,
) -> Result<(Vec<Json>, bool), String> {
    let mut found = Vec::new();
    let known = known_parts(&parts, &mut found);
    let mut marks = vec![shape.mark("ui-ring-track")];
    let mut sum = String::new();
    if known {
        let mut values = Vec::new();
        for (value, _) in &found {
            values.push(decimal_units(value).ok_or_else(|| {
                format!(
                    "the part's value `{value}`: a number is digits, optionally a point and at \
                     most 9 digits after it"
                )
            })?);
        }
        sum = total(&values);
        for (arc, (_, tone)) in arcs(&values).into_iter().zip(&found) {
            let mut mark = shape.mark("ui-ring-arc");
            let a = &mut mark["a"];
            a["pathLength"] = json!("100");
            a["stroke-dasharray"] = json!(format!("{} 100", arc.length));
            a["stroke-dashoffset"] = json!(format!("-{}", arc.start));
            if let Some(tone) = tone {
                a["data-tone"] = json!(tone);
            }
            marks.push(mark);
        }
    }
    let figure = json!({ "el": "div", "a": { "class": "ui-ring-figure" }, "c": [
        { "el": "svg", "a": shape.chart(), "c": marks },
        { "el": "p", "a": { "class": "ui-ring-total" }, "c": [
            { "el": "span", "a": { "class": "ui-ring-sum" }, "c": [{ "t": sum }] },
            { "t": " " },
            { "el": "span", "a": { "class": "ui-ring-unit" }, "c": [{ "t": label }] },
        ] },
    ] });
    let list = json!({ "el": "ul", "a": { "class": "ui-ring-parts" }, "c": parts });
    Ok((vec![figure, list], known))
}

/// The value and the tone of each staged part, in their order, through the
/// items of expanded repetitions; false when a part, its value or its tone
/// is known only at run time.
fn known_parts(nodes: &[Json], out: &mut Vec<(String, Option<String>)>) -> bool {
    for n in nodes {
        if let Some(value) = n.get("part") {
            let (Json::String(value), None) = (value, n.get("tone")) else {
                return false;
            };
            let tone = n.pointer("/a/data-tone").and_then(Json::as_str);
            out.push((value.clone(), tone.map(str::to_string)));
        } else if n.get("seg").is_some() {
            let kids = n.get("c").and_then(Json::as_array);
            if !kids.is_none_or(|kids| known_parts(kids, out)) {
                return false;
            }
        } else if n.get("if").is_some() || n.get("each").is_some() || n.get("query").is_some() {
            return false;
        }
    }
    true
}

#[cfg(test)]
mod tests {
    use super::*;

    fn units(values: &[&str]) -> Vec<u128> {
        values
            .iter()
            .map(|v| decimal_units(v).unwrap_or_else(|| panic!("{v}")))
            .collect()
    }

    /// The one rule of an arc, on the cases the runtime's node test holds
    /// (`ringArcs`, `ringTotal`).
    #[test]
    fn the_arcs_of_a_ring_fill_it() {
        let of = |values: &[&str]| -> Vec<String> {
            arcs(&units(values))
                .into_iter()
                .map(|a| format!("{}+{}", a.start, a.length))
                .collect()
        };
        assert_eq!(
            of(&["2", "1", "1"]),
            ["0.00+50.00", "50.00+25.00", "75.00+25.00"]
        );
        assert_eq!(
            of(&["1", "1", "1"]),
            ["0.00+33.33", "33.33+33.33", "66.66+33.34"]
        );
        assert_eq!(of(&["0", "3"]), ["0.00+0.00", "0.00+100.00"]);
        assert_eq!(of(&["1.5", "0.5"]), ["0.00+75.00", "75.00+25.00"]);
        assert_eq!(of(&["0", "0"]), ["0.00+0.00", "0.00+0.00"]);
        assert_eq!(
            of(&["9223372036854775807", "1"]),
            ["0.00+99.99", "99.99+0.01"]
        );
        assert_eq!(of(&[]), Vec::<String>::new());
    }

    #[test]
    fn the_sum_is_written_as_a_number_is() {
        assert_eq!(total(&units(&["2", "1", "1"])), "4");
        assert_eq!(total(&units(&["1.5", "0.25"])), "1.75");
        assert_eq!(total(&units(&["0.5", "0.5"])), "1");
        assert_eq!(total(&units(&["0", "0"])), "0");
        assert_eq!(total(&[]), "0");
    }
}
