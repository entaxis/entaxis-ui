//! The types of a page's bindings, as the model declares them: the type text
//! of a parameter (`ui::FormScope<ui::TraceLine>`) read as a spec-model/1
//! TypeRef, the type of a field path through record types with their type
//! arguments substituted, and what a record type declares about its fields
//! by its `check` clauses: `identity(<field>)`, the field that identifies an
//! item among the items of a list, and `unique(<field>)`, a list field whose
//! items never repeat (`.model/ir.spec`, RepeatKey).

use spec_model::{Expr, TypeDecl, TypeRef};

use crate::model::Ir;

/// The TypeRef of a type text: a name, with type arguments in `<...>`.
pub(crate) fn parse(text: &str) -> Option<TypeRef> {
    let mut p = TypeParser {
        chars: text.chars().filter(|c| !c.is_whitespace()).collect(),
        at: 0,
    };
    let ty = p.ty()?;
    (p.at == p.chars.len()).then_some(ty)
}

struct TypeParser {
    chars: Vec<char>,
    at: usize,
}

impl TypeParser {
    fn ty(&mut self) -> Option<TypeRef> {
        let start = self.at;
        while self
            .chars
            .get(self.at)
            .is_some_and(|c| self.word(self.at) || *c == ':' || (*c == '-' && self.joins(self.at)))
        {
            self.at += 1;
        }
        if self.at == start {
            return None;
        }
        let name: String = self.chars[start..self.at].iter().collect();
        let mut args = Vec::new();
        if self.chars.get(self.at) == Some(&'<') {
            self.at += 1;
            loop {
                args.push(self.ty()?);
                match self.chars.get(self.at) {
                    Some(',') => self.at += 1,
                    Some('>') => {
                        self.at += 1;
                        break;
                    }
                    _ => return None,
                }
            }
        }
        Some(TypeRef::Named { name, args })
    }

    /// Whether the character `at` is a letter, a digit or `_`.
    fn word(&self, at: usize) -> bool {
        let c = self.chars.get(at);
        c.is_some_and(|c| c.is_ascii_alphanumeric() || *c == '_')
    }

    /// Whether the hyphen `at` joins two words of a name, as in the package
    /// `meters-live` (spec `docs/grammar.md`, a name with `-`).
    fn joins(&self, at: usize) -> bool {
        at > 0 && self.word(at - 1) && self.word(at + 1)
    }
}

/// `ty` without an `Option` around it.
pub(crate) fn unwrap_option(ty: &TypeRef) -> &TypeRef {
    match ty {
        TypeRef::Named { name, args } if name == "Option" && args.len() == 1 => {
            unwrap_option(&args[0])
        }
        other => other,
    }
}

/// The item type of a `List` or a `Set`, also inside an `Option`.
pub(crate) fn item(ty: &TypeRef) -> Option<TypeRef> {
    match unwrap_option(ty) {
        TypeRef::Named { name, args } if (name == "List" || name == "Set") && args.len() == 1 => {
            Some(args[0].clone())
        }
        _ => None,
    }
}

/// The declared record type `ty` names, also inside an `Option`, with the
/// type arguments it is given.
pub(crate) fn record<'m>(ir: &Ir<'m>, ty: &TypeRef) -> Option<(&'m TypeDecl, Vec<TypeRef>)> {
    match unwrap_option(ty) {
        TypeRef::Named { name, args } => {
            let decl = ir.type_decl(name)?;
            (decl.closed.is_empty() && !decl.fields.is_empty()).then(|| (decl, args.clone()))
        }
        _ => None,
    }
}

/// The type of the values of a `Map`, also inside an `Option`.
fn entry(ty: &TypeRef) -> Option<&TypeRef> {
    match unwrap_option(ty) {
        TypeRef::Named { name, args } if name == "Map" && args.len() == 2 => Some(&args[1]),
        _ => None,
    }
}

/// The type of the field `field` of a value of type `ty`; of a map, that of
/// the entry with this key.
pub(crate) fn field(ir: &Ir<'_>, ty: &TypeRef, field: &str) -> Option<TypeRef> {
    if let Some(value) = entry(ty) {
        return Some(value.clone());
    }
    let (decl, args) = record(ir, ty)?;
    let f = decl.field(field)?;
    if f.ty.signature().is_some() || decl.params.len() != args.len() {
        return None;
    }
    Some(substitute(&f.ty, &decl.params, &args))
}

/// Why a value of type `ty`, which a page reads as `read`, has no field path
/// `fields`: the first name that the declared types do not have. Nothing where
/// they have it, and nothing from the first type on that the model does not
/// declare or that holds a value of any kind. What a count counts (`counted`,
/// records/console-design.md D178) reads a field of a list of each item.
pub(crate) fn undeclared(
    ir: &Ir<'_>,
    ty: &TypeRef,
    read: &str,
    fields: &[String],
    counted: bool,
) -> Option<String> {
    let mut ty = ty.clone();
    let mut read = read.to_string();
    for name in fields {
        while let Some(of) = item(&ty).filter(|_| counted) {
            ty = of;
        }
        let shown = text(unwrap_option(&ty));
        if without_fields(ir, &ty) {
            return Some(format!(
                "`{read}` is a {shown}, which is no record, so it has no field `{name}`"
            ));
        }
        if entry(&ty).is_none() && record(ir, &ty)?.0.field(name).is_none() {
            return Some(format!(
                "`{read}` is a {shown}, which declares no field `{name}`"
            ));
        }
        ty = field(ir, &ty, name)?;
        read = format!("{read}.{name}");
    }
    None
}

/// Whether the values of type `ty` are the members of a closed set or of an
/// inline enum.
pub(crate) fn is_closed(ir: &Ir<'_>, ty: &TypeRef) -> bool {
    match unwrap_option(ty) {
        TypeRef::Enum { .. } => true,
        TypeRef::Named { name, .. } => ir.type_decl(name).is_some_and(|d| !d.closed.is_empty()),
        TypeRef::Signature { .. } => false,
    }
}

/// Whether no value of type `ty` has a field: a list, a set, a member of a
/// closed set, and the plain values of the language.
fn without_fields(ir: &Ir<'_>, ty: &TypeRef) -> bool {
    if is_closed(ir, ty) {
        return true;
    }
    let TypeRef::Named { name, .. } = unwrap_option(ty) else {
        return false;
    };
    matches!(
        name.as_str(),
        "Bool"
            | "Decimal"
            | "Digest"
            | "Duration"
            | "List"
            | "Natural"
            | "Number"
            | "Path"
            | "Set"
            | "Text"
            | "Time"
            | "Url"
    )
}

fn substitute(ty: &TypeRef, params: &[String], args: &[TypeRef]) -> TypeRef {
    match ty {
        TypeRef::Named { name, args: inner } if inner.is_empty() => params
            .iter()
            .position(|p| p == name)
            .map_or_else(|| ty.clone(), |i| args[i].clone()),
        TypeRef::Named { name, args: inner } => TypeRef::Named {
            name: name.clone(),
            args: inner.iter().map(|a| substitute(a, params, args)).collect(),
        },
        other => other.clone(),
    }
}

/// Whether `decl` declares the call `func(<field>)` among its checks.
fn declares(decl: &TypeDecl, func: &str, field: &str) -> bool {
    decl.checks.iter().any(|c| {
        matches!(c, Expr::Call { func: f, args } if f == func
            && matches!(args.as_slice(), [Expr::Field { path }] if path == field))
    })
}

/// Whether `decl` declares `field` its items' identity: `check identity(field)`.
pub(crate) fn declares_identity(decl: &TypeDecl, field: &str) -> bool {
    declares(decl, "identity", field)
}

/// Whether `decl` declares the items of its list field `field` distinct:
/// `check unique(field)`.
pub(crate) fn declares_unique(decl: &TypeDecl, field: &str) -> bool {
    declares(decl, "unique", field)
}

/// Whether a value of the declared type `actual` is a value of `expected`
/// as the page reads it (records/console-design.md D129): the same type; a
/// list or a set whose items fit; a record type that declares each field of
/// the expected record type with a type that fits, other fields left
/// unread; a closed set or an inline enum whose members are each a member
/// of the expected one. An `Option` fits only an `Option`, of a type that
/// fits. The error names the first place that does not fit.
pub(crate) fn fits(ir: &Ir<'_>, actual: &TypeRef, expected: &TypeRef) -> Result<(), String> {
    let refused = || format!("a {} is no {}", text(actual), text(expected));
    let members = |ty: &TypeRef| -> Option<Vec<String>> {
        match ty {
            TypeRef::Enum { members } => Some(members.clone()),
            TypeRef::Named { name, args } if args.is_empty() => ir
                .type_decl(name)
                .filter(|d| !d.closed.is_empty())
                .map(|d| d.closed.clone()),
            _ => None,
        }
    };
    if actual == expected {
        return Ok(());
    }
    if let (Some(given), Some(taken)) = (members(actual), members(expected)) {
        return match given.iter().find(|m| !taken.contains(m)) {
            Some(m) => Err(format!(
                "{}: the member {m} is none of {}",
                refused(),
                taken.join(", ")
            )),
            None => Ok(()),
        };
    }
    let (TypeRef::Named { name: a, args: aa }, TypeRef::Named { name: e, args: ea }) =
        (actual, expected)
    else {
        return Err(refused());
    };
    if a == e && matches!(e.as_str(), "List" | "Set" | "Option") && aa.len() == 1 && ea.len() == 1 {
        return fits(ir, &aa[0], &ea[0]).map_err(|why| {
            if e == "Option" {
                why
            } else {
                format!("an item: {why}")
            }
        });
    }
    match (record(ir, actual), record(ir, expected)) {
        (Some(_), Some((taken, _))) if a != "Option" && e != "Option" => {
            for f in &taken.fields {
                let Some(given) = field(ir, actual, &f.name) else {
                    return Err(format!("{a} declares no field `{}` of {e}", f.name));
                };
                let wanted = field(ir, expected, &f.name).ok_or_else(refused)?;
                fits(ir, &given, &wanted)
                    .map_err(|why| format!("the field `{}` of {a}: {why}", f.name))?;
            }
            Ok(())
        }
        _ => Err(refused()),
    }
}

/// The type of a list of points of a figure's past (records/console-design.md
/// D219).
pub(crate) const POINTS: &str = "List<ui::Point>";

/// Holds the items of the list type `ty` to points a line can be drawn of:
/// their times and their values are of a type that holds a number, a duration
/// or a text of one. A Value may hold one, and is read when it is drawn.
pub(crate) fn points(ir: &Ir<'_>, ty: &TypeRef) -> Result<(), String> {
    let item = item(ty).ok_or_else(|| format!("a {} is no {POINTS}", text(ty)))?;
    for (name, takes) in [
        ("at", &["Text", "Natural", "Duration", "Value"][..]),
        (
            "value",
            &["Text", "Natural", "Decimal", "Duration", "Value"][..],
        ),
    ] {
        let given = field(ir, &item, name)
            .ok_or_else(|| format!("{} declares no field `{name}` of ui::Point", text(&item)))?;
        let held = if name == "at" {
            &given
        } else {
            unwrap_option(&given)
        };
        if !matches!(held, TypeRef::Named { name, .. } if takes.contains(&name.as_str())) {
            return Err(format!(
                "the field `{name}` of {} is a {}: a line takes a {}",
                text(&item),
                text(&given),
                takes.join(", a ")
            ));
        }
    }
    Ok(())
}

/// The text of a TypeRef as spec writes it: `List<Text>`.
pub(crate) fn text(ty: &TypeRef) -> String {
    crate::service::type_text(ty)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn named(name: &str, args: Vec<TypeRef>) -> TypeRef {
        TypeRef::Named {
            name: name.into(),
            args,
        }
    }

    #[test]
    fn a_type_text_reads_as_its_type_ref() {
        assert_eq!(parse("Text"), Some(named("Text", vec![])));
        assert_eq!(
            parse("ui::FormScope<ui::TraceLine>"),
            Some(named("ui::FormScope", vec![named("ui::TraceLine", vec![])]))
        );
        assert_eq!(
            parse("Map<Text, List<Natural>>"),
            Some(named(
                "Map",
                vec![
                    named("Text", vec![]),
                    named("List", vec![named("Natural", vec![])])
                ]
            ))
        );
        let live = || named("meters-live::Gauge-2", vec![]);
        assert_eq!(parse("meters-live::Gauge-2"), Some(live()));
        assert_eq!(
            parse("Map<Text, meters-live::Gauge-2>"),
            Some(named("Map", vec![named("Text", vec![]), live()]))
        );
        for bad in [
            "",
            "List<",
            "List<Text",
            "A | B",
            "List<>",
            "Text>",
            "-meters::Gauge",
            "meters-::Gauge",
            "meters::-Gauge",
            "meters::Gauge-",
            "meters--live::Gauge",
            "List<meters::Gauge->",
        ] {
            assert_eq!(parse(bad), None, "{bad}");
        }
    }

    #[test]
    fn a_list_item_is_found_through_an_option() {
        let list = named("List", vec![named("Text", vec![])]);
        assert_eq!(item(&list), Some(named("Text", vec![])));
        assert_eq!(
            item(&named("Option", vec![list])),
            Some(named("Text", vec![]))
        );
        assert_eq!(item(&named("Text", vec![])), None);
    }
}
