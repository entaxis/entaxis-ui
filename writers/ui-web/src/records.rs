//! A model's records as values of a page (records/page-values-design.md
//! §2.2 and part 1 of its §3; records/console-design.md D170): the instance
//! an argument of form Record names, every instance of a type for one of
//! form Instances, and the value of a field of an instance as a path reads
//! it.
//!
//! Nothing is evaluated here. Over `spec-plugin/4` a field is read from the
//! values spec evaluated ([`crate::evaluated`]), a derived one and one a run
//! changes too: as the unit starts. Over `spec-plugin/3` the request carries
//! none, so a field is read as a run reads it through a reference to the
//! instance (`spec_model::builtin::through`, spec docs/contracts.md §3, row
//! `var`): the value the instance assigns, else the default its type
//! declares, of a field that never changes in a run. A derived field and a
//! field a run changes have no value on a page there. The answer of a query
//! has none over either, and a field neither the instance nor a default gives
//! a value is unknown: a path that reads one is refused by name, and none is
//! shown as an empty or a stored stand-in (org adr-0010).
//!
//! A path is judged against the types before any value is read
//! ([`judged`]): what a type declares of a name does not depend on which
//! records set a reference, so a derived field, a field a run changes, a
//! query, an event and a name no type declares are refused behind a
//! reference whether the records set it or leave it absent.

use spec_model::builtin::{self, Record};
use spec_model::{Field, Instance, TypeDecl, TypeRef, Value};

use crate::expr::PVal;
use crate::model::Ir;
use crate::types;

/// The rule a refusal of an unknown value ends with (D170): what is unknown
/// in the model for a value of a record, a field without a value, a read
/// through an absent reference, the result of an expression over an absent
/// value, refuses the page where it arises.
pub(crate) const NO_UNKNOWN: &str =
    "a page shows no unknown value of a model's record as an empty one, a false one or a branch";

/// Why a field of an instance gives a page no value.
pub(crate) enum Unread {
    /// The page breaks a rule: the type declares no such field, the field is
    /// an event, or the model gives it no value.
    Invalid(String),
    /// The model is sound and no value reaches the writer: a derived field,
    /// an answer of a query, a field a run changes, a value of a type a
    /// page does not read when it is built.
    Unsupported(String),
    /// The model leaves the value unknown: a field read through an absent
    /// reference and the number of items of an absent list. It refuses the
    /// page as an invalid one does, except beside an operand that decides
    /// an `and` or an `or` without it (records/console-design.md D191).
    Unknown(String),
}

/// The instance a name written in a unit of `package` names, as spec
/// resolves it there: a qualified name as written, a bare one in the unit's
/// package, else in the root package.
pub(crate) fn named<'m>(ir: &Ir<'m>, package: Option<&str>, name: &str) -> Option<&'m Instance> {
    if name.contains("::") {
        return ir.instance(name);
    }
    package
        .and_then(|p| ir.instance(&format!("{p}::{name}")))
        .or_else(|| ir.instance(name))
}

/// Every instance of exactly the type `ty` with the type arguments `args`,
/// in the model's order, each as the value a parameter takes.
pub(crate) fn instances(ir: &Ir<'_>, ty: &str, args: &[TypeRef]) -> Vec<PVal> {
    ir.model()
        .instances
        .iter()
        .filter(|i| i.ty == ty && i.args == args)
        .map(|i| PVal::Instance(i.name.as_str().into()))
        .collect()
}

/// The first of `records` that an installed package declares: its file lies in
/// the install location, `spec/packages/<name>/sha256-<hex>/` (spec
/// docs/manifest.md §11). The model has no other mark of such a package.
pub(crate) fn of_an_installed_package<'r>(ir: &Ir<'_>, records: &'r [PVal]) -> Option<&'r str> {
    records.iter().find_map(|r| match r {
        PVal::Instance(name) => ir
            .span(name)
            .is_some_and(|s| installed(&s.file))
            .then_some(&**name),
        _ => None,
    })
}

fn installed(file: &str) -> bool {
    let parts: Vec<&str> = file.split('/').collect();
    parts.windows(4).any(|w| {
        w[..2] == ["spec", "packages"]
            && w[3]
                .strip_prefix("sha256-")
                .is_some_and(|hex| hex.len() == 64 && hex.bytes().all(|b| b.is_ascii_hexdigit()))
    })
}

/// The field `field` as the type `ty`, declared by `decl`, declares it,
/// when a record of the type stores a value for it that a page reads; else
/// why a page reads none: the type declares no such name, or it is a query,
/// an event, or where no evaluated value reaches the writer a derived field
/// or a field a run changes. This is judged on the declaration alone, before
/// any value. `holder` names the record in a refusal: the instance, or the
/// path that reads a reference to one.
fn declared<'m>(
    ir: &Ir<'_>,
    decl: &'m TypeDecl,
    ty: &str,
    holder: &str,
    field: &str,
) -> Result<&'m Field, Unread> {
    let Some(f) = decl.field(field) else {
        return Err(Unread::Invalid(format!(
            "`{holder}` is a {ty}, which declares no field `{field}`"
        )));
    };
    if f.query {
        return Err(Unread::Unsupported(format!(
            "the field `{field}` of {ty} is a query, and a page shows only the values a model \
             stores: no evaluated answer of a query reaches the writer yet"
        )));
    }
    if f.ty.signature().is_some() {
        return Err(Unread::Invalid(format!(
            "`{field}` of {ty} is an event, no value"
        )));
    }
    let stored_alone = |what: &str| {
        Unread::Unsupported(format!(
            "the field `{field}` of {ty} {what}, and a page shows only the values a model \
             stores: a request of spec-plugin/3 carries no evaluated state of the model, so \
             `{holder}` has no value for `{field}` here (spec-plugin/4 carries it)"
        ))
    };
    if ir.records().is_some() {
        return Ok(f);
    }
    if f.derived.is_some() {
        return Err(stored_alone("is derived"));
    }
    if decl.fixed_field(field).is_none() {
        return Err(stored_alone(
            "changes in a run, as its machine's state or by an update",
        ));
    }
    Ok(f)
}

/// Judges the fields `fields`, which a path reads in turn from the instance
/// `instance`, against the types alone, before any value is read: the first
/// of them from the instance's type, each further one from the declared
/// type of the field before it, through a reference and an `Option` of one.
/// So a name is refused the same whether the records set the reference
/// before it or leave it absent. `at` is the path that reads the instance;
/// a refusal names the instance for the first field and, behind a
/// reference, the path that reads the record, since no value says which
/// record it is. The judgement ends at a type that is no record type the
/// model declares: what a path reads there is the value's to say.
pub(crate) fn judged(
    ir: &Ir<'_>,
    instance: &str,
    at: &str,
    fields: &[String],
) -> Result<(), Unread> {
    let Some(inst) = ir.instance(instance) else {
        return Ok(());
    };
    let mut ty = TypeRef::Named {
        name: inst.ty.clone(),
        args: inst.args.clone(),
    };
    let mut holder = instance.to_string();
    let mut read = at.to_string();
    for field in fields {
        let TypeRef::Named { name, .. } = types::unwrap_option(&ty) else {
            return Ok(());
        };
        let Some(decl) = ir.type_decl(name).filter(|d| d.closed.is_empty()) else {
            return Ok(());
        };
        declared(ir, decl, name, &holder, field)?;
        let Some(next) = types::field(ir, &ty, field) else {
            return Ok(());
        };
        read = format!("{read}.{field}");
        holder = read.clone();
        ty = next;
    }
    Ok(())
}

/// The value of the field `field` of the instance `instance`, evaluated
/// where the request carries one, else as the model stores it; or why a page
/// has none.
pub(crate) fn field(ir: &Ir<'_>, instance: &str, field: &str) -> Result<PVal, Unread> {
    let Some(inst) = ir.instance(instance) else {
        return Err(Unread::Invalid(format!(
            "the model has no instance `{instance}`"
        )));
    };
    let ty = inst.ty.as_str();
    let Some(decl) = ir.type_decl(ty) else {
        return Err(Unread::Invalid(format!(
            "`{instance}` is a {ty}, a type the model does not declare"
        )));
    };
    let f = declared(ir, decl, ty, instance, field)?;
    let of_type = TypeRef::Named {
        name: ty.to_string(),
        args: inst.args.clone(),
    };
    let field_ty = types::field(ir, &of_type, field).unwrap_or_else(|| f.ty.clone());
    if let Some(records) = ir.records() {
        return records.field(ir, instance, field, &field_ty);
    }
    let record = Record {
        ty,
        values: &inst.values,
    };
    let Some(value) = builtin::through(ir.model(), record, field) else {
        return Err(Unread::Invalid(format!(
            "`{instance}` gives its field `{field}` no value and {ty} declares no default for \
             it: the value is unknown in the model, and {NO_UNKNOWN}"
        )));
    };
    stored(value, &field_ty).map_err(|type_name| {
        Unread::Unsupported(format!(
            "the field `{field}` of {ty} holds a {type_name}, which a page reads from a \
             service's answer alone: a stored value of a model's record is a text, a number, a \
             Boolean, a duration, a member, an absent option, a record or a list of these"
        ))
    })
}

/// The stored value `value` of the declared type `ty` as a page reads it,
/// or the name of the type a page does not read when it is built: a Map,
/// whose entries a list holds, and a Value, which holds a value of any
/// kind.
fn stored(value: &Value, ty: &TypeRef) -> Result<PVal, String> {
    let ty = types::unwrap_option(ty);
    let name = match ty {
        TypeRef::Named { name, .. } => name.as_str(),
        _ => "",
    };
    if matches!(name, "Map" | "Value") {
        return Err(name.to_string());
    }
    Ok(match value {
        // The absent value is stored and known (spec docs/records.md §2).
        Value::Absent => PVal::StoredAbsent,
        Value::Bool { value } => PVal::Bool(*value),
        Value::Nat { value } => PVal::Nat(*value),
        Value::Duration { ms } => PVal::Duration(*ms),
        Value::Text { value } => PVal::text(value),
        // A decimal is the member its canonical numeral names (contracts
        // §1, Values).
        Value::Member { name: member } => match builtin::decimal(value) {
            Some(units) if name == "Decimal" => PVal::Decimal(units.into()),
            _ => PVal::Member(member.clone()),
        },
        Value::Ref { name } => PVal::Instance(name.as_str().into()),
        Value::List { items } => {
            let item = types::item(ty).unwrap_or_else(|| TypeRef::Named {
                name: String::new(),
                args: Vec::new(),
            });
            PVal::list(
                items
                    .iter()
                    .map(|i| stored(i, &item))
                    .collect::<Result<_, _>>()?,
            )
        }
    })
}
