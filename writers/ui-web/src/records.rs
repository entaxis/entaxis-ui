//! A model's records as values of a page (records/page-values-design.md
//! §2.2 and part 1 of its §3; records/console-design.md D170): the instance
//! an argument of form Record names, every instance of a type for one of
//! form Instances, and the value of a field of an instance as a path reads
//! it.
//!
//! The values are the model's own. A field is read as a run reads it
//! through a reference to the instance (`spec_model::builtin::through`,
//! spec docs/contracts.md §3, row `var`): the value the instance assigns,
//! else the default its type declares, of a field that never changes in a
//! run. Nothing is evaluated here. A derived field, the answer of a query
//! and a field a run changes have no value on a page until an evaluated
//! state of the model reaches the writer, and a field neither the instance
//! nor a default gives a value is unknown: a path that reads one is refused
//! by name, and none is shown as an empty or a stored stand-in (org
//! adr-0010).

use spec_model::builtin::{self, Record};
use spec_model::{Instance, TypeRef, Value};

use crate::expr::PVal;
use crate::model::Ir;
use crate::types;

/// Why a field of an instance gives a page no value.
pub(crate) enum Unread {
    /// The page breaks a rule: the type declares no such field, the field is
    /// an event, or the model gives it no value.
    Invalid(String),
    /// The model is sound and no value reaches the writer: a derived field,
    /// an answer of a query, a field a run changes, a value of a type a
    /// page does not read when it is built.
    Unsupported(String),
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
pub(crate) fn instances(ir: &Ir<'_>, ty: &str, args: &[TypeRef]) -> PVal {
    PVal::list(
        ir.model()
            .instances
            .iter()
            .filter(|i| i.ty == ty && i.args == args)
            .map(|i| PVal::Instance(i.name.as_str().into()))
            .collect(),
    )
}

/// The value the model stores for the field `field` of the instance
/// `instance`, or why a page has none.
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
    let Some(f) = decl.field(field) else {
        return Err(Unread::Invalid(format!(
            "`{instance}` is a {ty}, which declares no field `{field}`"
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
             stores: no evaluated state of the model reaches the writer yet, so `{instance}` \
             has no value for `{field}` here"
        ))
    };
    if f.derived.is_some() {
        return Err(stored_alone("is derived"));
    }
    if decl.fixed_field(field).is_none() {
        return Err(stored_alone(
            "changes in a run, as its machine's state or by an update",
        ));
    }
    let record = Record {
        ty,
        values: &inst.values,
    };
    let Some(value) = builtin::through(ir.model(), record, field) else {
        return Err(Unread::Invalid(format!(
            "`{instance}` gives its field `{field}` no value and {ty} declares no default for \
             it: the value is unknown in the model, and a page shows no unknown value as an \
             empty one"
        )));
    };
    let declared = TypeRef::Named {
        name: ty.to_string(),
        args: inst.args.clone(),
    };
    let field_ty = types::field(ir, &declared, field).unwrap_or_else(|| f.ty.clone());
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
        Value::Absent => PVal::Absent,
        Value::Bool { value } => PVal::Bool(*value),
        Value::Nat { value } => PVal::Nat(*value),
        Value::Duration { ms } => PVal::Duration(*ms),
        Value::Text { value } => PVal::text(value),
        // A decimal is the member its canonical numeral names (contracts
        // §1, Values).
        Value::Member { name: member } => match builtin::decimal(value) {
            Some(units) if name == "Decimal" => PVal::Decimal(units),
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
