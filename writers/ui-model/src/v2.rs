//! The service view of a `spec-model/2` model (spec `docs/contracts.md` §1,
//! `spec-model/2`; schema `crates/protocol/schemas/4/spec-model.schema.json`,
//! slice A4): the same [`ServiceView`] that [`crate::service_view`] gives of
//! a `spec-model/1` model, so the console reads either. The `spec-model/1`
//! path stays until the switch (crate map §5.2 B12).
//!
//! What it reads of the model:
//!
//! - `types`: an `enum` is a closed set, its members without payload; a
//!   `struct` that is not `lifted` is a record type without a machine (a
//!   served record of `spec 0.1` among them, which keeps its
//!   `compat.collection`); a `lifted` struct is the result of the operation
//!   that returns it; an `alias` (such as `Natural`, `natural`) is no record
//!   type;
//! - `systems`: `name`, `package`, `lifecycle` (or the field the
//!   lifecycle document says spec inferred, G11); `params` are
//!   the fields fixed by an instance (`scope`), `state` the fields (the
//!   lifecycle field left out), `lets` the computed ones (`derived`), each
//!   with its `type` and its `default`; `operations` are the events, each
//!   with its `input`, the fields of the lifted struct it `returns`, and
//!   `refusal_set` with the members of that enum, or its `refuses`;
//! - `seq`, where `embed` records it, for the order of `spec-model/1`;
//! - `instances` (`spec-model/1`'s `Instance`, unchanged in `spec-model/2`).
//!
//! The machine comes from the lifecycle document ([`crate::lifecycle`]),
//! never from the conditions of requires and outcomes. A form this view
//! cannot present is refused by name ([`ViewError::Unsupported`]), never
//! left out. As of `spec-model/1`, which types are served and on which paths
//! is no part of the view (crate doc): a system's `collection` and a
//! struct's `compat.collection` are not read here.

use std::collections::BTreeMap;

use spec_model::v2::{self, Expr, Member, Model, Operation, Type, TypeKind};
use spec_model::{Assignment, Param, TypeRef, Value};

use crate::lifecycle::Lifecycle;
use crate::{
    Event, FieldView, InstanceView, ModelVersion, Refusal, ServiceType, ServiceView, ViewError,
};

/// The service view of `model`, its machines from `lifecycle`.
pub fn service_view_v2(model: &Model, lifecycle: &Lifecycle) -> Result<ServiceView, ViewError> {
    let mut closed_sets = BTreeMap::new();
    for t in model.types.iter().filter(|t| t.kind == TypeKind::Enum) {
        let mut members = Vec::new();
        for m in &t.members {
            if m.payload.is_some() {
                return Err(unsupported(
                    format!("type:{}", t.name),
                    format!("the member `{}` carries a payload", m.name),
                ));
            }
            members.push(m.name.clone());
        }
        closed_sets.insert(t.name.clone(), members);
    }
    // spec-model/1 lists record types in one list; spec-model/2 puts them in
    // two, and `embed` keeps each one's place in `seq`.
    let mut entries: Vec<(Option<u32>, ServiceType)> = Vec::new();
    for t in model
        .types
        .iter()
        .filter(|t| t.kind == TypeKind::Struct && !t.lifted)
    {
        entries.push((t.seq, record(t)?));
    }
    for s in &model.systems {
        entries.push((s.seq, system(model, s, lifecycle, &closed_sets)?));
    }
    entries.sort_by_key(|(seq, _)| seq.unwrap_or(u32::MAX));
    let mut types: Vec<ServiceType> = entries.into_iter().map(|(_, t)| t).collect();
    for instance in &model.instances {
        let Some(owner) = types.iter_mut().find(|t| t.name == instance.ty) else {
            return Err(ViewError::UnknownType {
                instance: instance.name.clone(),
                type_name: instance.ty.clone(),
            });
        };
        // An instance's values are `spec-model/2`'s (B2f); the view holds
        // them as `spec-model/1`'s, which the console's records take.
        let values = instance
            .values
            .iter()
            .map(|v| {
                Ok(Assignment {
                    field: v.field.clone(),
                    value: value_v1(&v.value).map_err(|what| {
                        unsupported(
                            format!("instance:{}/value:{}", instance.name, v.field),
                            what,
                        )
                    })?,
                })
            })
            .collect::<Result<_, ViewError>>()?;
        owner.instances.push(InstanceView {
            name: instance.name.clone(),
            package: instance.package.clone(),
            values,
        });
    }
    Ok(ServiceView {
        types,
        closed_sets,
        version: ModelVersion::V2,
    })
}

fn unsupported(node: String, what: String) -> ViewError {
    ViewError::Unsupported { node, what }
}

/// A struct: a record type of plain fields, without a machine or events.
fn record(t: &Type) -> Result<ServiceType, ViewError> {
    let mut fields = Vec::new();
    for f in &t.fields {
        let node = format!("type:{}/field:{}", t.name, f.name);
        if f.init.is_some() {
            return Err(unsupported(node, "a start value given by `init`".into()));
        }
        fields.push(FieldView {
            name: f.name.clone(),
            ty: f.ty.clone(),
            scope: false,
            derived: false,
            default: default(&node, f.default.as_ref())?,
        });
    }
    Ok(ServiceType {
        name: t.name.clone(),
        package: t.package.clone(),
        machine: None,
        fields,
        events: Vec::new(),
        refusals: Vec::new(),
        instances: Vec::new(),
    })
}

fn system(
    model: &Model,
    s: &v2::System,
    lifecycle: &Lifecycle,
    closed_sets: &BTreeMap<String, Vec<String>>,
) -> Result<ServiceType, ViewError> {
    // The lifecycle field the system names, or the one spec inferred for
    // it (G11, the document's `inferred`).
    let lifecycle_field = s.lifecycle.clone().or_else(|| {
        lifecycle
            .system(&s.name)
            .filter(|l| l.inferred)
            .map(|l| l.field.clone())
    });
    let machine = match &lifecycle_field {
        Some(field) => {
            let Some(l) = lifecycle.system(&s.name) else {
                return Err(ViewError::NoLifecycle {
                    system: s.name.clone(),
                });
            };
            if &l.field != field {
                return Err(unsupported(
                    format!("system:{}", s.name),
                    format!(
                        "its lifecycle field is `{field}`, and the lifecycle document names `{}`",
                        l.field
                    ),
                ));
            }
            Some(l.machine().map_err(ViewError::Lifecycle)?)
        }
        None => None,
    };
    let node = |kind: &str, name: &str| format!("system:{}/{kind}:{name}", s.name);
    let mut fields: Vec<(Option<u32>, FieldView)> = Vec::new();
    for p in &s.params {
        let n = node("param", &p.item.name);
        if p.item.init.is_some() {
            return Err(unsupported(n, "a start value given by `init`".into()));
        }
        fields.push((
            p.seq,
            FieldView {
                name: p.item.name.clone(),
                ty: p.item.ty.clone(),
                scope: true,
                derived: false,
                default: default(&n, p.item.default.as_ref())?,
            },
        ));
    }
    for f in s
        .state
        .iter()
        .filter(|f| lifecycle_field.as_deref() != Some(f.item.name.as_str()))
    {
        let n = node("state", &f.item.name);
        if f.item.init.is_some() {
            return Err(unsupported(n, "a start value given by `init`".into()));
        }
        fields.push((
            f.seq,
            FieldView {
                name: f.item.name.clone(),
                ty: f.item.ty.clone(),
                scope: false,
                derived: false,
                default: default(&n, f.item.default.as_ref())?,
            },
        ));
    }
    for l in &s.lets {
        fields.push((
            l.seq,
            FieldView {
                name: l.item.name.clone(),
                ty: l.item.ty.clone(),
                scope: false,
                derived: true,
                default: None,
            },
        ));
    }
    fields.sort_by_key(|(seq, _)| seq.unwrap_or(u32::MAX));
    let mut operations: Vec<&Member<Operation>> = s.operations.iter().collect();
    operations.sort_by_key(|o| o.seq.unwrap_or(u32::MAX));
    let mut events = Vec::new();
    let mut refusals: Vec<String> = Vec::new();
    for o in operations {
        let event = event(model, s, &o.item, closed_sets)?;
        for member in event.refusal.iter().flat_map(|r| &r.members) {
            if !refusals.contains(member) {
                refusals.push(member.clone());
            }
        }
        events.push(event);
    }
    Ok(ServiceType {
        name: s.name.clone(),
        package: s.package.clone(),
        machine,
        fields: fields.into_iter().map(|(_, f)| f).collect(),
        events,
        refusals,
        instances: Vec::new(),
    })
}

fn event(
    model: &Model,
    s: &v2::System,
    o: &Operation,
    closed_sets: &BTreeMap<String, Vec<String>>,
) -> Result<Event, ViewError> {
    let node = format!("system:{}/operation:{}", s.name, o.name);
    let mut inputs = Vec::new();
    for p in &o.input {
        if p.default.is_some() || p.init.is_some() {
            return Err(unsupported(
                node.clone(),
                format!("the input `{}` has a start value", p.name),
            ));
        }
        inputs.push(Param {
            name: p.name.clone(),
            ty: p.ty.clone(),
        });
    }
    let outputs = match &o.returns {
        None => Vec::new(),
        Some(TypeRef::Named { name, args }) if args.is_empty() => {
            match model
                .types
                .iter()
                .find(|t| &t.name == name && t.lifted && t.kind == TypeKind::Struct)
            {
                Some(result) => result
                    .fields
                    .iter()
                    .map(|f| Param {
                        name: f.name.clone(),
                        ty: f.ty.clone(),
                    })
                    .collect(),
                None => {
                    return Err(unsupported(
                        node,
                        format!("it returns `{name}`, which is no result struct of named fields"),
                    ));
                }
            }
        }
        Some(_) => {
            return Err(unsupported(
                node,
                "it returns a value that is no result struct of named fields".into(),
            ));
        }
    };
    let refusal = match &o.refusal_set {
        Some(set) => match closed_sets.get(set) {
            Some(members) => Some(Refusal {
                set: Some(set.clone()),
                members: members.clone(),
            }),
            None => {
                return Err(ViewError::UnknownRefusal {
                    type_name: s.name.clone(),
                    event: o.name.clone(),
                    refusal: set.clone(),
                });
            }
        },
        None if !o.refuses.is_empty() => Some(Refusal {
            set: None,
            members: o.refuses.iter().map(|r| r.reason.clone()).collect(),
        }),
        None => None,
    };
    Ok(Event {
        name: o.name.clone(),
        inputs,
        outputs,
        refusal,
    })
}

/// A declared default as `spec-model/1` holds it: a literal whose value has
/// a `spec-model/1` form; any other default is refused by name.
fn default(node: &str, e: Option<&Expr>) -> Result<Option<Value>, ViewError> {
    match e {
        None => Ok(None),
        Some(Expr::Lit { value }) => value_v1(value)
            .map(Some)
            .map_err(|what| unsupported(node.to_string(), format!("its default is {what}"))),
        Some(_) => Err(unsupported(
            node.to_string(),
            "its default is an expression, not a literal".into(),
        )),
    }
}

/// The milliseconds of a duration of `seconds` (spec-model/2 holds a
/// duration as its seconds, a decimal numeral: G9), when they are a whole
/// number from 0 to 2^63 - 1, as spec-model/1 holds a duration.
fn ms_of(seconds: &str) -> Option<u64> {
    let (whole, frac) = seconds.split_once('.').unwrap_or((seconds, ""));
    let frac = frac.trim_end_matches('0');
    if whole.starts_with('-') || frac.len() > 3 {
        return None;
    }
    let ms = whole
        .parse::<u64>()
        .ok()?
        .checked_mul(1000)?
        .checked_add(format!("{frac:0<3}").parse::<u64>().ok()?)?;
    (ms <= spec_model::builtin::MAX_NATURAL).then_some(ms)
}

/// The canonical numeral of a `spec-model/1` Decimal (contracts §1: digits,
/// a point, digits, the trailing zeros of the fraction dropped down to one
/// digit, at most 9 after the point), the member that holds it there, of a
/// decimal of `spec-model/2`, which holds its numeral as written
/// (`-1.50`, `7`); none for a negative one, one of more digits after the
/// point, or one above the bound.
fn numeral_v1(value: &str) -> Option<String> {
    let (whole, frac) = value.split_once('.').unwrap_or((value, ""));
    let frac = frac.trim_end_matches('0');
    if whole.is_empty() || !whole.bytes().all(|b| b.is_ascii_digit()) || frac.len() > 9 {
        return None;
    }
    let whole = whole.trim_start_matches('0');
    let whole = if whole.is_empty() { "0" } else { whole };
    let frac = if frac.is_empty() { "0" } else { frac };
    // At most 9223372036.854775807, the bound of a Decimal there.
    let scaled = whole
        .parse::<u128>()
        .ok()?
        .checked_mul(1_000_000_000)?
        .checked_add(format!("{frac:0<9}").parse::<u128>().ok()?)?;
    (scaled <= u128::from(spec_model::builtin::MAX_NATURAL)).then(|| format!("{whole}.{frac}"))
}

/// The `spec-model/1` form of a `spec-model/2` value, or what it is when it
/// has none.
pub fn value_v1(v: &v2::Value) -> Result<Value, String> {
    Ok(match v {
        v2::Value::Bool { value } => Value::Bool { value: *value },
        v2::Value::Int {
            value,
            natural: true,
        } if *value >= 0 => Value::Nat {
            value: *value as u64,
        },
        v2::Value::Int { .. } => return Err("an Int".into()),
        v2::Value::Number { .. } => return Err("a Number".into()),
        v2::Value::Decimal { value } => Value::Member {
            name: numeral_v1(value).ok_or("a decimal that spec-model/1 cannot hold")?,
        },
        // Use the compiler's canonical base64url projection. A masked
        // value cannot be a spec-model/1 string (adr-0110 and adr-0111).
        v2::Value::Octets { .. } => v2::step_value_of_v1(v)?,
        v2::Value::Secret { .. } => return Err("a Secret".into()),
        v2::Value::String { value } => Value::Text {
            value: value.clone(),
        },
        v2::Value::Duration { seconds } => Value::Duration {
            ms: ms_of(seconds).ok_or("a Duration that is no whole number of milliseconds")?,
        },
        v2::Value::Time { .. } => return Err("a Time".into()),
        v2::Value::Member {
            name,
            payload: None,
            ..
        } => Value::Member { name: name.clone() },
        v2::Value::Member { .. } => return Err("a member with a payload".into()),
        v2::Value::Record { .. } => return Err("a record".into()),
        v2::Value::List { items } => Value::List {
            items: items.iter().map(value_v1).collect::<Result<_, _>>()?,
        },
        v2::Value::Map { entries } => Value::List {
            items: entries
                .iter()
                .map(|e| {
                    Ok(Value::List {
                        items: vec![value_v1(&e.key)?, value_v1(&e.value)?],
                    })
                })
                .collect::<Result<_, String>>()?,
        },
        v2::Value::Null => return Err("null".into()),
        v2::Value::Ref { name } => Value::Ref { name: name.clone() },
    })
}
