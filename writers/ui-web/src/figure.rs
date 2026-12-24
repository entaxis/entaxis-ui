//! Figures and the totals of a table (records/console-design.md D222): a
//! number as the text of a Cell, what the figures of a column come to, and
//! the parts of a table that holds them. The writer says a figure it knows,
//! and the runtime every other (`figureUnits`, `figureText` and `columnTotal`
//! in runtime/app.js), by the same rules and held to the same cases
//! (tests/figure-cases.json). A figure is counted in billionths, so a sum of
//! decimals is exact.

use crate::compile::{decimal_units, filled, header_row, holds_tag, kids_of, tag_of};
use crate::html::segment_part;
use serde_json::{Map, Value as Json, json};

const ONE: i128 = 1_000_000_000;

/// The figure `text` in billionths: digits, optionally a sign before them and
/// a point with at most 9 digits after them; none for another text and for a
/// figure beyond a Natural.
pub(crate) fn units(text: &str) -> Option<i128> {
    let (sign, digits) = match text.strip_prefix('-') {
        Some(rest) => (-1, rest),
        None => (1, text),
    };
    Some(sign * i128::try_from(decimal_units(digits)?).ok()?)
}

/// A figure in billionths as a numeral: no trailing zeros after its point,
/// and no point without a digit after it.
pub(crate) fn numeral(units: i128) -> String {
    let sign = if units < 0 { "-" } else { "" };
    let whole = units.abs() / ONE;
    match units.abs() % ONE {
        0 => format!("{sign}{whole}"),
        fraction => format!(
            "{sign}{whole}.{}",
            format!("{fraction:09}").trim_end_matches('0')
        ),
    }
}

/// The text of a figure in billionths: its thousands apart by a narrow
/// no-break space, and with `digits` that many after its point, a half
/// rounded away from 0.
pub(crate) fn text(units: i128, digits: Option<u32>) -> String {
    let step = digits.map_or(1, |d| 10_i128.pow(9 - d.min(9)));
    let rounded = (units.abs() + step / 2) / step * step;
    let whole = (rounded / ONE).to_string();
    let mut out = String::new();
    if units < 0 && rounded > 0 {
        out.push('-');
    }
    for (i, digit) in whole.chars().enumerate() {
        if i > 0 && (whole.len() - i).is_multiple_of(3) {
            out.push('\u{202f}');
        }
        out.push(digit);
    }
    let fraction = format!("{:09}", rounded % ONE);
    let fraction = match digits {
        Some(d) => &fraction[..d.min(9) as usize],
        None => fraction.trim_end_matches('0'),
    };
    if !fraction.is_empty() {
        out.push('.');
        out.push_str(fraction);
    }
    out
}

/// The total of the figures `values`, their sum or the largest; none without
/// one.
fn total(sum: bool, values: &[i128]) -> Option<i128> {
    let largest = values.iter().max().copied()?;
    Some(if sum { values.iter().sum() } else { largest })
}

/// How a figure is said: a duration in its own units, a number with its
/// `digits` and its `unit`, a text of the page or its live parts.
pub(crate) struct Form<'a> {
    duration: bool,
    digits: Option<u32>,
    unit: Option<&'a Json>,
}

impl<'a> Form<'a> {
    /// The form `say` gives a figure, as the runtime reads it.
    pub(crate) fn of(say: &'a Map<String, Json>, duration: bool) -> Self {
        let digits = say.get("digits").and_then(Json::as_u64);
        Form {
            duration,
            digits: digits.and_then(|d| u32::try_from(d).ok()),
            unit: say.get("unit"),
        }
    }
}

/// The staged children of a Cell that says the figure `units`.
pub(crate) fn said(units: i128, form: &Form) -> Vec<Json> {
    if form.duration {
        let ms = u64::try_from(units / ONE).unwrap_or(0);
        return vec![json!({ "t": crate::time::span(ms, false) })];
    }
    let text = text(units, form.digits);
    match form.unit {
        None => vec![json!({ "t": text })],
        Some(Json::String(unit)) => vec![json!({ "t": format!("{text}\u{a0}{unit}") })],
        Some(unit) => vec![
            json!({ "t": format!("{text}\u{a0}") }),
            json!({ "t": unit }),
        ],
    }
}

/// What the cells of a column hold.
#[derive(Clone, Copy, PartialEq, Eq)]
enum Column {
    Number,
    Duration,
    Other,
}

fn attribute<'a>(node: &'a Json, name: &str) -> Option<&'a Json> {
    node.get("a")?.get(name)
}

/// The rows of `nodes`, also those of repetitions and choices.
fn rows<'a>(nodes: &'a [Json], out: &mut Vec<&'a Json>) {
    for n in nodes {
        match tag_of(n) {
            Some("tr") => out.push(n),
            Some(_) => {}
            None => rows(kids_of(n), out),
        }
    }
}

/// Whether every row of `nodes` is known when the page is built.
fn known(nodes: &[Json]) -> bool {
    nodes
        .iter()
        .all(|n| tag_of(n).is_some() || n.get("seg").is_some() && known(kids_of(n)))
}

/// Whether an element `tag` of `nodes` is there however the page runs.
pub(crate) fn stands(nodes: &[Json], tag: &str) -> bool {
    nodes
        .iter()
        .any(|n| tag_of(n) == Some(tag) || n.get("seg").is_some() && stands(kids_of(n), tag))
}

/// How many cells of a row are known when the page is built.
fn width(row: &Json) -> usize {
    let mut found = Vec::new();
    let _ = cells(kids_of(row), &mut found);
    found.len()
}

/// The cells of a row, through the items of expanded repetitions and keyed
/// calls; none when one is there only while the page runs.
fn cells<'a>(nodes: &'a [Json], out: &mut Vec<&'a Json>) -> Option<()> {
    for n in nodes {
        if tag_of(n).is_some() {
            out.push(n);
        } else if n.get("seg").is_some() {
            cells(kids_of(n), out)?;
        } else {
            return None;
        }
    }
    Some(())
}

/// The cells of `nodes` in turn, each with its column, to write into.
fn each_cell(
    nodes: &mut [Json],
    column: &mut usize,
    write: &mut dyn FnMut(usize, &mut Json) -> Result<(), String>,
) -> Result<(), String> {
    for n in nodes {
        if tag_of(n).is_some() {
            write(*column, n)?;
            *column += 1;
        } else if let Some(Json::Array(kids)) = n.get_mut("c") {
            each_cell(kids, column, write)?;
        }
    }
    Ok(())
}

fn holds(row: &Json, name: &str) -> bool {
    let mut found = Vec::new();
    let _ = cells(kids_of(row), &mut found);
    found.iter().any(|c| attribute(c, name).is_some())
}

/// The ID of the caption among the parts of a table, which [`table`] puts
/// first, as an attribute of the table names it.
pub(crate) fn caption_id(parts: &[Json]) -> Option<Json> {
    let caption = parts.first().filter(|k| tag_of(k) == Some("caption"))?;
    let id = segment_part(caption.get("id")?);
    Some(json!([{ "path": 0, "s": "." }, id]))
}

/// A table's staged children as its parts, and whether the runtime counts or
/// orders its rows: the caption, when its first child is one, the leading rows
/// of header cells known when the page is built as `thead`, the last rows that
/// hold a total as `tfoot`, and every other row, template or item as `tbody`.
/// The line `empty` stands in a body of its own after it, unless a row is known
/// when the page is built; the style sheet shows it while there is no row.
/// The error says what stands in a wrong place.
pub(crate) fn table(
    mut kids: Vec<Json>,
    empty: Option<String>,
) -> Result<(Vec<Json>, bool), String> {
    let caption = (kids.first().and_then(tag_of) == Some("caption")).then(|| kids.remove(0));
    if holds_tag(&kids, "caption") {
        return Err(
            "a Caption of a Table is its first child, once and outside any repetition \
                    or choice"
                .into(),
        );
    }
    let head = kids
        .iter()
        .take_while(|k| tag_of(k) == Some("tr") && header_row(kids_of(k)))
        .count();
    let mut body = kids.split_off(head);
    let total = |k: &&Json| tag_of(k) == Some("tr") && holds(k, "data-total");
    let mut foot = body.split_off(body.len() - body.iter().rev().take_while(total).count());
    let mut found = Vec::new();
    rows(&body, &mut found);
    if found.iter().any(|row| holds(row, "data-total")) {
        return Err(
            "the total of a column stands in the last rows of its Table, after every row \
                    it counts and outside any repetition or choice"
                .into(),
        );
    }
    if found
        .iter()
        .chain(&foot.iter().collect::<Vec<_>>())
        .any(|row| holds(row, "data-sorts"))
    {
        return Err(
            "a HeaderCell that sorts heads a column: it stands in the first rows of its \
                    Table, each of header cells alone"
                .into(),
        );
    }
    let sorts = kids.iter().any(|row| holds(row, "data-sorts"));
    let one = matches!(&body[..], [only] if only.get("each").is_some());
    if sorts && !one && !known(&body) {
        return Err(
            "a HeaderCell that sorts needs rows its reader can order: all of them known \
                    when the page is built, or one repetition"
                .into(),
        );
    }
    let counts = sorts || !foot.is_empty();
    let columns = match columns(&found)? {
        Some(columns) => columns,
        None if counts => {
            return Err(
                "a Table with a total or a column to sort by holds the same cells in \
                        each row: one of its cells is there only while the page runs"
                    .into(),
            );
        }
        None => Vec::new(),
    };
    for row in &mut kids {
        let Some(Json::Array(heads)) = row.get_mut("c") else {
            continue;
        };
        each_cell(heads, &mut 0, &mut |i, cell| {
            if columns.get(i).is_some_and(|c| *c != Column::Other) {
                cell["a"]["data-figures"] = json!("");
            }
            Ok(())
        })?;
    }
    let settled = known(&body);
    for row in &mut foot {
        let Some(Json::Array(totals)) = row.get_mut("c") else {
            continue;
        };
        each_cell(totals, &mut 0, &mut |i, cell| {
            if attribute(cell, "data-total").is_none() {
                return Ok(());
            }
            let column = columns.get(i).copied().unwrap_or(Column::Other);
            if column == Column::Other && !found.is_empty() {
                return Err(format!(
                    "the total of column {} counts figures: no Cell of that column shows a \
                     `number` or a `duration`",
                    i + 1
                ));
            }
            if column == Column::Duration {
                cell["total"]["duration"] = json!(true);
            }
            if settled {
                count(cell, &found, i);
            }
            Ok(())
        })?;
    }
    let mut out: Vec<Json> = caption.into_iter().collect();
    let line = empty.filter(|_| !stands(&body, "tr")).map(|text| {
        let width = kids.iter().chain(found.iter().copied()).map(width).max();
        let width = width.unwrap_or(1).max(1).to_string();
        json!({ "el": "tbody", "a": { "class": "ui-empty" }, "c": [
            { "el": "tr", "c": [{ "el": "td", "a": { "colspan": width }, "c": [{ "t": text }] }] },
        ] })
    });
    if !kids.is_empty() {
        out.push(json!({ "el": "thead", "c": kids }));
    }
    let hidden = found.is_empty() || !settled;
    if !body.is_empty() || line.is_some() {
        out.push(json!({ "el": "tbody", "c": body }));
    }
    out.extend(line);
    if !foot.is_empty() {
        let mut part = json!({ "el": "tfoot", "c": foot });
        if hidden {
            part["b"] = json!({ "hidden": true });
        }
        out.push(part);
    }
    Ok((out, counts))
}

/// What each column of the rows holds; none when a cell is there only while
/// the page runs.
fn columns(rows: &[&Json]) -> Result<Option<Vec<Column>>, String> {
    let mut out: Vec<Column> = Vec::new();
    for row in rows {
        let mut found = Vec::new();
        if cells(kids_of(row), &mut found).is_none() {
            return Ok(None);
        }
        for (i, cell) in found.into_iter().enumerate() {
            let kind = if attribute(cell, "data-figure").is_none() {
                Column::Other
            } else if attribute(cell, "data-duration").is_some() {
                Column::Duration
            } else {
                Column::Number
            };
            match out.get(i) {
                None => out.push(kind),
                Some(Column::Other) => out[i] = kind,
                Some(held) if *held != kind && kind != Column::Other => {
                    return Err(format!("column {} holds numbers and durations", i + 1));
                }
                Some(_) => {}
            }
        }
    }
    Ok(Some(out))
}

/// Writes the total of the column `i` of the rows `rows` into its Cell, unless
/// one of its figures is known only while the page runs.
fn count(cell: &mut Json, rows: &[&Json], i: usize) {
    let mut values = Vec::new();
    let mut missing = 0;
    for row in rows {
        let mut found = Vec::new();
        let _ = cells(kids_of(row), &mut found);
        let Some(figure) = found
            .get(i)
            .filter(|c| attribute(c, "data-figure").is_some())
        else {
            continue;
        };
        if figure.get("figure").is_some() {
            return;
        }
        match attribute(figure, "data-figure")
            .and_then(Json::as_str)
            .and_then(units)
        {
            Some(value) => values.push(value),
            None => missing += 1,
        }
    }
    let say = cell["total"].as_object().expect("what a total says");
    let form = Form::of(say, say.contains_key("duration"));
    let mut kids = match total(cell["a"]["data-total"] == "sum", &values) {
        Some(units) => said(units, &form),
        None => vec![json!({ "t": filled(&say["unknown"], &[], &[]) })],
    };
    let mut note = |text: String| {
        kids.push(json!({
            "el": "span", "a": { "class": "ui-figure-note" }, "c": [{ "t": text }],
        }));
    };
    if !values.is_empty() {
        if let Some(largest) = say.get("largest") {
            note(filled(largest, &[], &[]));
        }
        if missing > 0 {
            note(filled(
                &say["missing"],
                &["missing"],
                &[missing.to_string()],
            ));
        }
    }
    cell["c"] = Json::Array(kids);
}

#[cfg(test)]
mod tests {
    use super::*;

    fn cases() -> Json {
        serde_json::from_str(include_str!("../tests/figure-cases.json")).expect("JSON")
    }

    fn of(text: &Json) -> i128 {
        let text = text.as_str().expect("a text");
        units(text).unwrap_or_else(|| panic!("{text}"))
    }

    /// The one rule of a figure, on the cases the runtime holds.
    #[test]
    fn a_figure_groups_its_thousands_and_rounds_to_its_digits() {
        for case in cases()["texts"].as_array().expect("the texts") {
            let digits = case["digits"]
                .as_u64()
                .map(|d| u32::try_from(d).expect("small"));
            assert_eq!(text(of(&case["value"]), digits), case["text"], "{case}");
        }
    }

    #[test]
    fn a_total_is_exact() {
        for case in cases()["sums"].as_array().expect("the sums") {
            let values: Vec<i128> = case["values"]
                .as_array()
                .expect("values")
                .iter()
                .map(of)
                .collect();
            let said = |sum| total(sum, &values).map(numeral);
            assert_eq!(said(true).as_deref(), case["sum"].as_str(), "{case}");
            assert_eq!(said(false).as_deref(), case["largest"].as_str(), "{case}");
        }
    }

    #[test]
    fn a_text_that_is_no_figure_is_none() {
        for text in cases()["none"].as_array().expect("the texts of no figure") {
            assert_eq!(units(text.as_str().expect("a text")), None, "{text}");
        }
    }
}
