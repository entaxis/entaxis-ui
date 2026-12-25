//! What the model declares of its systems, as values of a page
//! (records/console-design.md D235): the systems an argument of form Declared
//! names, each a `ui::System` with the params the page asks for.
//!
//! Nothing is evaluated here. The value of a param is the literal its
//! declaration gives, or the literal a variant gives in its place. A param
//! that a run computes, one without a value and one whose value is an
//! expression are refused by name.

use spec_model::v2::{Expr, Model, Param, System, Value, Variant};

use crate::Refusal;
use crate::expr::PVal;
use crate::model::Obj;

/// The system the record `d` of type `ui::Declared` names, as a `ui::System`.
pub(crate) fn system(d: &Obj<'_, '_>, model: &Model) -> Result<PVal, Refusal> {
    let name = d.req_text("system")?;
    let Some(system) = of_name(model, d.package(), name) else {
        return Err(d.invalid(format!("`{name}` names no system of the model")));
    };
    let variant = match d.text("variant")? {
        Some(name) => Some(variant(d, system, name)?),
        None => None,
    };
    let source = d.text("source")?;
    if let Some(key) = source
        && !model
            .packages
            .iter()
            .any(|p| p.sources.iter().any(|s| s.key == key))
    {
        return Err(d.invalid(format!(
            "no package of the model declares the source `{key}`"
        )));
    }
    let mut parameters = Vec::new();
    for pick in d.references("parameters")? {
        let pick = d.ir().obj(pick, "ui::ParameterPick")?;
        parameters.push(parameter(&pick, system, variant, source)?);
    }
    let scenarios = system.scenarios.iter().map(|s| PVal::text(&s.item.name));
    Ok(PVal::record(vec![
        ("key", PVal::text(d.req_text("key")?)),
        ("name", PVal::text(&system.name)),
        ("summary", optional(system.summary.as_deref())),
        ("variant", optional(variant.map(|v| v.name.as_str()))),
        ("parameters", PVal::list(parameters)),
        ("scenarios", PVal::list(scenarios.collect())),
    ]))
}

/// The system a unit of `package` names `name`: a qualified name as written,
/// a bare one in the unit's package, else in the root package.
fn of_name<'m>(model: &'m Model, package: Option<&str>, name: &str) -> Option<&'m System> {
    package
        .filter(|_| !name.contains("::"))
        .and_then(|p| model.systems.named(&format!("{p}::{name}")))
        .or_else(|| model.systems.named(name))
}

fn variant<'m>(d: &Obj<'_, '_>, system: &'m System, name: &str) -> Result<&'m Variant, Refusal> {
    let all = system.variants.iter().map(|v| &v.item);
    let names = all.clone().map(|v| v.name.as_str()).collect();
    let mut found = all.filter(|v| v.name == name);
    found.next().ok_or_else(|| {
        d.invalid(format!(
            "{} has no variant `{name}`{}",
            system.name,
            listed(names)
        ))
    })
}

/// What a refused name could have been.
fn listed(names: Vec<&str>) -> String {
    if names.is_empty() {
        return ", and it has none".into();
    }
    format!(": it has {}", names.join(", "))
}

/// The param the record `pick` of type `ui::ParameterPick` names, as a
/// `ui::DeclaredParameter`.
fn parameter(
    pick: &Obj<'_, '_>,
    system: &System,
    variant: Option<&Variant>,
    source: Option<&str>,
) -> Result<PVal, Refusal> {
    let name = pick.req_text("parameter")?;
    let mut all = system.params.iter().map(|p| &p.item);
    let Some(param) = all.find(|p| p.name == name) else {
        let names = system.params.iter().map(|p| p.item.name.as_str());
        return Err(pick.invalid(format!(
            "{} has no param `{name}`{}",
            system.name,
            listed(names.collect())
        )));
    };
    let given = variant.and_then(|v| v.given.params.iter().find(|u| u.field == name));
    let refused = |why: &str| {
        let of = variant.map_or(String::new(), |v| format!(" in the variant `{}`", v.name));
        pick.unsupported(format!(
            "the param `{name}` of {}{of} {why}: a page shows the value a param declares, and \
             the writer evaluates none",
            system.name
        ))
    };
    let held = match (given, &param.default) {
        (Some(update), _) => &update.value,
        (None, Some(default)) => default,
        (None, None) if param.init.is_some() => {
            return Err(refused("is computed when the system starts"));
        }
        (None, None) => return Err(refused("declares no value")),
    };
    let Some(value) = quantity(held, param) else {
        return Err(refused(
            "holds neither a number, a text, a Boolean, a duration, a member nor a list of these",
        ));
    };
    let cited = match given {
        Some(_) => source,
        None => system
            .sources
            .get(&format!("params.{name}"))
            .map(String::as_str),
    };
    Ok(PVal::record(vec![
        ("name", PVal::text(name)),
        ("label", PVal::text(pick.text("label")?.unwrap_or(name))),
        ("summary", optional(param.summary.as_deref())),
        ("value", value),
        ("source", optional(cited)),
        ("changed", PVal::Bool(given.is_some())),
    ]))
}

fn optional(text: Option<&str>) -> PVal {
    text.map_or(PVal::StoredAbsent, PVal::text)
}

/// The literal `held` of `param` as a `ui::Quantity`, none for an expression
/// and for a value that has no text here.
fn quantity(held: &Expr, param: &Param) -> Option<PVal> {
    let unit = param.unit.as_deref().unwrap_or_default();
    let (value, text) = match held {
        Expr::List { items } => {
            let items = items.iter().map(|i| literal(i).and_then(plain));
            let items = items.collect::<Option<Vec<String>>>()?.join(", ");
            (items.clone(), with_unit(&items, unit))
        }
        _ => {
            let value = literal(held)?;
            let text = match number(value) {
                Some(n) => measured(n, unit),
                None => with_unit(&plain(value)?, unit),
            };
            (plain(value)?, text)
        }
    };
    // An empty text is a value too, and an empty list: the page shows the
    // literal the unit writes.
    let empty = match held {
        Expr::List { .. } => "[]",
        _ => "\"\"",
    };
    let shown = |text: String| PVal::text(if text.is_empty() { empty } else { &text });
    Some(PVal::record(vec![
        ("value", shown(value)),
        ("unit", PVal::text(unit)),
        ("text", shown(text)),
    ]))
}

fn literal(e: &Expr) -> Option<&Value> {
    match e {
        Expr::Lit { value } => Some(value),
        _ => None,
    }
}

/// A value as the model holds it: a text without quotes, a member by its
/// name, a whole number without a point, any other as spec writes it.
fn plain(value: &Value) -> Option<String> {
    match value {
        Value::String { value } => Some(value.clone()),
        Value::Member {
            name,
            payload: None,
            ..
        } => Some(name.clone()),
        Value::Number { .. } => {
            let text = value.canonical();
            Some(text.strip_suffix(".0").map_or(text.clone(), String::from))
        }
        Value::Bool { .. } | Value::Int { .. } | Value::Decimal { .. } | Value::Duration { .. } => {
            Some(value.canonical())
        }
        _ => None,
    }
}

fn number(value: &Value) -> Option<f64> {
    match value {
        Value::Int { value, .. } => Some(*value as f64),
        Value::Number { value } => Some(*value),
        Value::Decimal { value } => value.parse().ok(),
        _ => None,
    }
}

const PREFIXES: [(f64, &str); 11] = [
    (1e12, "T"),
    (1e9, "G"),
    (1e6, "M"),
    (1e3, "k"),
    (1.0, ""),
    (1e-3, "m"),
    (1e-6, "µ"),
    (1e-9, "n"),
    (1e-12, "p"),
    (1e-15, "f"),
    (1e-18, "a"),
];

/// Whether a unit takes a prefix for a large number and for a small one. A
/// unit is one by itself or per second; every other stands as it is written.
fn takes_prefix(unit: &str) -> (bool, bool) {
    let base = unit
        .strip_suffix("::s")
        .or_else(|| unit.strip_suffix("/s"))
        .unwrap_or(unit);
    match base {
        "W" | "V" | "A" | "Hz" | "J" | "F" | "H" | "ohm" | "N" | "T" | "Pa" | "eV" | "m" => {
            (true, true)
        }
        "B" | "bit" => (true, false),
        "s" => (false, base == unit),
        _ => (false, false),
    }
}

/// The number `x` with its unit, as a person reads it: `0.0006` and `W` is
/// `600 µW`. A prefix keeps the number between 1 and 1000 where the unit
/// takes one.
fn measured(x: f64, unit: &str) -> String {
    let (large, small) = takes_prefix(unit);
    let size = x.abs();
    // What is shown as 1000 of one prefix is 1 of the next.
    let fits = |(factor, _): &&(f64, &str)| {
        size >= factor * 0.9995 && (*factor <= 1.0 || large) && (*factor >= 1.0 || small)
    };
    let least = if small { PREFIXES[10] } else { (1.0, "") };
    let (factor, prefix) = match size {
        0.0 => (1.0, ""),
        _ => *PREFIXES.iter().find(fits).unwrap_or(&least),
    };
    with_unit(&digits(x / factor), &format!("{prefix}{unit}"))
}

/// The number `x` with at least three digits that count: a whole digit is
/// never rounded away, and no zero ends a fraction. From five whole digits on
/// the thousands stand apart. A number below a thousandth or from 10^15 on has
/// an exponent.
fn digits(x: f64) -> String {
    let size = x.abs();
    let trimmed = |text: &str| {
        if !text.contains('.') {
            return text.to_string();
        }
        text.trim_end_matches('0').trim_end_matches('.').to_string()
    };
    if size != 0.0 && !(1e-3..1e15).contains(&size) {
        let text = format!("{x:.2e}");
        let (mantissa, exponent) = text.split_once('e').unwrap_or((&text, "0"));
        return format!("{}e{exponent}", trimmed(mantissa));
    }
    let places = match size {
        0.0 => 0,
        _ => (2 - size.log10().floor() as i32).max(0) as usize,
    };
    let text = trimmed(&format!("{size:.places$}"));
    let (whole, fraction) = match text.split_once('.') {
        Some((whole, fraction)) => (whole, format!(".{fraction}")),
        None => (text.as_str(), String::new()),
    };
    let mut out = String::from(if x < 0.0 { "-" } else { "" });
    for (i, digit) in whole.chars().enumerate() {
        if whole.len() > 4 && i > 0 && (whole.len() - i).is_multiple_of(3) {
            out.push('\u{202f}');
        }
        out.push(digit);
    }
    out + &fraction
}

/// `text` with the unit `unit` behind it, as it is read: `m::s2` is `m/s²`
/// and `ohm` is `Ω`.
fn with_unit(text: &str, unit: &str) -> String {
    if unit.is_empty() || text.is_empty() {
        return text.to_string();
    }
    let part = |part: &str| {
        let part = match part.strip_suffix("ohm") {
            Some(prefix) => format!("{prefix}Ω"),
            None => part.to_string(),
        };
        for (power, sign) in [('2', '²'), ('3', '³')] {
            if let Some(base) = part.strip_suffix(power) {
                let base = base.strip_suffix('^').unwrap_or(base);
                if matches!(base, "m" | "mm" | "cm" | "km" | "um" | "nm" | "s" | "V") {
                    return format!("{base}{sign}");
                }
            }
        }
        part
    };
    let unit = unit.replace("::", "/");
    let unit: Vec<String> = unit.split('/').map(part).collect();
    format!("{text} {}", unit.join("/"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_number_takes_the_prefix_its_unit_has() {
        for (x, unit, text) in [
            (0.0006, "W", "600 µW"),
            (0.001, "A", "1 mA"),
            (2200.0, "W", "2.2 kW"),
            (999.7, "W", "1 kW"),
            (999.4, "W", "999 W"),
            (0.0, "W", "0 W"),
            (-0.07, "V", "-70 mV"),
            (24.8, "ohm", "24.8 Ω"),
            (4700.0, "ohm", "4.7 kΩ"),
            (3e-19, "J", "0.3 aJ"),
            (5400.0, "s", "5400 s"),
            (0.002, "s", "2 ms"),
            (1.5e9, "bit::s", "1.5 Gbit/s"),
            (0.5, "bit", "0.5 bit"),
            (0.24, "m::s", "240 mm/s"),
        ] {
            assert_eq!(measured(x, unit), text, "{x} {unit}");
        }
    }

    #[test]
    fn a_unit_without_a_prefix_stands_as_it_is_read() {
        for (x, unit, text) in [
            (0.0017, "m3", "0.0017 m³"),
            (0.0118, "m2", "0.0118 m²"),
            (9.80665, "m::s2", "9.81 m/s²"),
            (9.80665, "m/s^2", "9.81 m/s²"),
            (396_894.0, "kg", "396\u{202f}894 kg"),
            (1969.0, "", "1969"),
            (0.25, "", "0.25"),
            (1.380649e-23, "J::K", "1.38e-23 J/K"),
            (100.0, "C", "100 C"),
            (3.0, "mM", "3 mM"),
        ] {
            assert_eq!(measured(x, unit), text, "{x} {unit}");
        }
    }
}
