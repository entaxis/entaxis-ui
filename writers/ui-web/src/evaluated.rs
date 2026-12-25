//! What a request of `spec-plugin/4` says of a model's records
//! (records/page-values-design.md §9): their declarations in `spec-model/2`
//! and the values spec evaluated for them.
//!
//! The IR is read from `spec-model/1` ([`crate::v4`]). A record of the unit
//! can have what that model has no form of: a computed value, an `Int`, a
//! function, an alias. [`ir`] takes such a declaration by its shape: the
//! names of its fields and their types, which a page reads. Its rules,
//! expressions and operations stay with spec. The package `ui` is never
//! taken by its shape: the writer reads all of it.
//!
//! A value is never computed here ([`Records`]). Of an instance of a system
//! it is the one of `WriterRequest.state`: a param, a state field or a let,
//! as `spec sim --v2 --step --initial` prints it. Of an instance of a struct
//! it is the one the model holds: assigned, else the default, else `null` of
//! a field that may be absent. What has no value there refuses the page by
//! the instance, the field and the reason.

use std::collections::{BTreeSet, HashMap};

use serde::Deserialize;
use serde_json::Value as Json;
use spec_model::{Assignment, Expr, Field, Instance, Model, Param, TypeDecl, TypeRef, Value, v2};
use spec_protocol::v4::{EvaluatedInstance, EvaluatedLet, EvaluatedState, Stopped};

use crate::expr::{Numeral, PVal, Real};
use crate::model::Ir;
use crate::records::{NO_UNKNOWN, Unread};
use crate::{Refusal, UNSUPPORTED, types};

/// The package of the entaxis-ui IR, whose types are the writer's own
/// vocabulary.
pub(crate) const IR_PACKAGE: &str = "ui";

/// The records of a request: its model and what spec evaluated.
#[derive(Clone, Copy)]
pub(crate) struct Records<'r> {
    pub(crate) model: &'r v2::Model,
    pub(crate) state: &'r EvaluatedState,
}

/// The model the pages are read from: the projection of `model` to
/// `spec-model/1`, with every declaration of the unit that has no form
/// there taken by its shape. A form of the IR itself without one refuses the
/// model.
pub(crate) fn ir(model: &v2::Model) -> Result<Model, Refusal> {
    let mut held = model.clone();
    let mut apart: BTreeSet<(&str, String)> = BTreeSet::new();
    let mut ir = loop {
        match v2::project(&held) {
            Ok(ir) => break ir,
            Err(refused) => {
                let known = apart.len();
                apart.extend(refused.forms.iter().filter_map(|f| of_unit(model, &f.node)));
                if apart.len() == known {
                    return Err(no_form(&refused));
                }
                take_out(&mut held, &apart);
            }
        }
    };
    if apart.is_empty() {
        return Ok(ir);
    }
    let out = |kind: &'static str, name: &str| apart.contains(&(kind, name.to_string()));
    for t in &mut ir.types {
        if t.package.as_deref() != Some(IR_PACKAGE) {
            for f in &mut t.fields {
                f.ty = plain(model, &f.ty);
            }
        }
    }
    for t in model.types.iter().filter(|t| out("type", &t.name)) {
        ir.types.extend(shape_of_type(model, t));
    }
    for s in model.systems.iter().filter(|s| out("system", &s.name)) {
        ir.types.push(shape_of_system(model, s));
    }
    // In the order of the model, which a page shows records in.
    let mut held: HashMap<String, Instance> = std::mem::take(&mut ir.instances)
        .into_iter()
        .map(|i| (i.name.clone(), i))
        .collect();
    ir.instances = model
        .instances
        .iter()
        .map(|i| held.remove(&i.name).unwrap_or_else(|| shape_of_instance(i)))
        .collect();
    for (kind, name) in &apart {
        let node = format!("{kind}:{name}");
        if let Some(span) = model.spans.get(&node) {
            let node = match *kind {
                "system" => format!("type:{name}"),
                _ => node,
            };
            ir.spans.insert(node, span.clone());
        }
    }
    Ok(ir)
}

fn no_form(refused: &v2::Unsupported) -> Refusal {
    let forms: Vec<String> = refused.forms.iter().map(|f| f.to_string()).collect();
    Refusal {
        code: UNSUPPORTED,
        message: format!(
            "ui-web reads the IR from the projection of the model to spec-model/1 \
             (spec_model::v2::project), which this model has none of: {}",
            forms.join("; ")
        ),
        span: None,
    }
}

/// The declaration the node `node` stands in, when it is one of the unit and
/// none of the IR. What a page names no part of is one of the unit in every
/// package.
fn of_unit(model: &v2::Model, node: &str) -> Option<(&'static str, String)> {
    if let Some(name) = node.strip_prefix("obligation:") {
        return Some(("obligation", name.to_string()));
    }
    let (kind, name) = node.split('/').next()?.split_once(':')?;
    let outside = |package: &Option<String>| package.as_deref() != Some(IR_PACKAGE);
    let kind = match kind {
        "system" => {
            let s = model.systems.named(name)?;
            outside(&s.package).then_some("system")
        }
        "type" => {
            let t = model.types.named(name)?;
            outside(&t.package).then_some("type")
        }
        "instance" => {
            let i = model.instances.iter().find(|i| i.name == name)?;
            let ir = i.ty.starts_with("ui::");
            (!ir).then_some("instance")
        }
        "contract" => Some("contract"),
        "standard" => Some("standard"),
        "requirement" => Some("requirement"),
        "profile" => Some("profile"),
        "package" => Some("package"),
        "adapter" => Some("adapter"),
        "implementation" => Some("implementation"),
        "function" => Some("function"),
        _ => None,
    }?;
    Some((kind, name.to_string()))
}

/// `model` without the declarations `apart`.
fn take_out(model: &mut v2::Model, apart: &BTreeSet<(&str, String)>) {
    let held = |kind: &'static str, name: &str| !apart.contains(&(kind, name.to_string()));
    model.systems.retain(|s| held("system", &s.name));
    model.types.retain(|t| held("type", &t.name));
    model.instances.retain(|i| held("instance", &i.name));
    model.contracts.retain(|c| held("contract", &c.name));
    model.standards.retain(|s| held("standard", &s.name));
    model.requirements.retain(|r| held("requirement", &r.name));
    model.standard_profiles.retain(|p| held("profile", &p.name));
    model.packages.retain(|p| held("package", &p.name));
    model.adapters.retain(|a| held("adapter", &a.name));
    model
        .implementations
        .retain(|i| held("implementation", &i.name));
    model.functions.retain(|f| held("function", &f.name));
    model
        .obligations
        .retain(|o| held("obligation", &format!("{}/{}", o.owner, o.name)));
}

/// The type `ty` of `spec-model/2` as the IR writes types: an alias by the
/// type it stands for, a lifted enum by its members, a built-in type by the
/// name the IR has for it.
fn plain(model: &v2::Model, ty: &TypeRef) -> TypeRef {
    let TypeRef::Named { name, args } = ty else {
        return ty.clone();
    };
    let args: Vec<TypeRef> = args.iter().map(|a| plain(model, a)).collect();
    if let Some(t) = model.types.named(name) {
        if t.lifted && t.kind == v2::TypeKind::Enum {
            return TypeRef::Enum {
                members: t.members.iter().map(|m| m.name.clone()).collect(),
            };
        }
        if let (false, Some(base)) = (t.natural, &t.base) {
            return plain(model, &v2::substitute(base, &t.params, &args));
        }
    }
    let name = match name.as_str() {
        "String" => "Text",
        "Int" => "Natural",
        "decimal" => "Decimal",
        "Any" | "json" => "Value",
        other => other,
    };
    TypeRef::Named {
        name: name.to_string(),
        args,
    }
}

fn data(model: &v2::Model, name: &str, ty: &TypeRef) -> Field {
    Field {
        name: name.to_string(),
        ty: plain(model, ty),
        scope: false,
        query: false,
        derived: None,
        default: None,
    }
}

/// The literal `e` as a value of the IR, none of one without a form there.
fn literal(e: &v2::Expr) -> Option<Value> {
    match e {
        v2::Expr::Lit { value } => v2::step_value_of_v1(value).ok(),
        _ => None,
    }
}

/// A struct with its fields and the rules that `spec-model/1` can write, an
/// enum with its members; none of an alias, which [`plain`] resolves.
fn shape_of_type(model: &v2::Model, t: &v2::Type) -> Option<TypeDecl> {
    let mut decl = TypeDecl {
        name: t.name.clone(),
        package: t.package.clone(),
        context: t.context.clone(),
        params: t.params.clone(),
        collection: t.compat.as_ref().map(|c| c.collection.clone()),
        ..TypeDecl::default()
    };
    match t.kind {
        v2::TypeKind::Alias => return None,
        v2::TypeKind::Enum => decl.closed = t.members.iter().map(|m| m.name.clone()).collect(),
        v2::TypeKind::Struct => {
            decl.fields = t
                .fields
                .iter()
                .map(|f| Field {
                    default: f.default.as_ref().and_then(literal),
                    ..data(model, &f.name, &f.ty)
                })
                .collect();
            decl.checks = t
                .rules
                .iter()
                .filter_map(|r| v2::predicate_clause(model, &r.cond, true))
                .collect::<Vec<Expr>>();
        }
    }
    Some(decl)
}

/// A system as a record: its params, state fields and lets, and its
/// operations, which hold no value. A name that a param and a state field
/// share stands once, and [`Records::field`] refuses it.
fn shape_of_system(model: &v2::Model, s: &v2::System) -> TypeDecl {
    let params = s.params.iter().map(|p| (&p.item.name, &p.item.ty));
    let state = s.state.iter().map(|f| (&f.item.name, &f.item.ty));
    let lets = s.lets.iter().map(|l| (&l.item.name, &l.item.ty));
    let mut fields: Vec<Field> = Vec::new();
    for (name, ty) in params.chain(state).chain(lets) {
        if !fields.iter().any(|f| f.name == *name) {
            fields.push(data(model, name, ty));
        }
    }
    for o in s.operations.iter().map(|o| &o.item) {
        let signature = TypeRef::Signature {
            params: o
                .input
                .iter()
                .map(|i| Param {
                    name: i.name.clone(),
                    ty: plain(model, &i.ty),
                })
                .collect(),
            results: Vec::new(),
            refuses: None,
        };
        if !fields.iter().any(|f| f.name == o.name) {
            fields.push(Field {
                query: o.kind == v2::OperationKind::Query,
                ..data(model, &o.name, &signature)
            });
        }
    }
    TypeDecl {
        name: s.name.clone(),
        package: s.package.clone(),
        context: s.context.clone(),
        params: s.type_params.clone(),
        collection: s.collection.clone(),
        fields,
        ..TypeDecl::default()
    }
}

/// An instance with the values that `spec-model/1` can write. A page reads
/// its values from [`Records`].
fn shape_of_instance(i: &v2::Instance) -> Instance {
    Instance {
        name: i.name.clone(),
        package: i.package.clone(),
        context: i.context.clone(),
        ty: i.ty.clone(),
        args: i.args.clone(),
        values: i
            .values
            .iter()
            .filter_map(|v| {
                Some(Assignment {
                    field: v.field.clone(),
                    value: v2::step_value_of_v1(&v.value).ok()?,
                })
            })
            .collect(),
    }
}

impl Records<'_> {
    /// The value of the field `field`, of the type `ty`, of the instance
    /// `instance`, or why a page has none.
    pub(crate) fn field(
        &self,
        ir: &Ir<'_>,
        instance: &str,
        field: &str,
        ty: &TypeRef,
    ) -> Result<PVal, Unread> {
        let Some(inst) = self.model.instances.iter().find(|i| i.name == instance) else {
            return Err(Unread::Invalid(format!(
                "the model has no instance `{instance}`"
            )));
        };
        let of = inst.ty.as_str();
        let held = |v: &v2::Value| {
            self.page_value(ir, v, ty)
                .map_err(|NotShown { at, why }| match why {
                    Why::Kind(kind) => Unread::Unsupported(format!(
                        "the field `{field}{at}` of {of} holds a {kind}, which a page does not \
                         show: a value of a model's record is a text, a number, a \
                         Boolean, a duration, a member, an absent option, a record or a list \
                         of these"
                    )),
                    Why::Other(why) => {
                        Unread::Invalid(format!("the field `{field}{at}` of {of} {why}"))
                    }
                })
        };
        if self.model.systems.named(of).is_some() {
            let value = self.evaluated(instance, of, field)?;
            if let Some(at) = unknown(value, field) {
                return Err(is_unknown(instance, &at));
            }
            return match v2::Value::deserialize(value) {
                Ok(v) => held(&v),
                // The model's reader takes no secret, and a request says of
                // one that it is one.
                Err(_) => Err(Unread::Unsupported(format!(
                    "the field `{field}` of {of} holds a {}, which a page does not show",
                    value["kind"].as_str().unwrap_or("value without a kind")
                ))),
            };
        }
        if let Some(v) = inst.values.iter().find(|v| v.field == field) {
            return held(&v.value);
        }
        let declared = self
            .model
            .types
            .named(of)
            .and_then(|t| t.fields.iter().find(|f| f.name == field));
        match declared.map(|f| (&f.default, &f.ty)) {
            Some((Some(v2::Expr::Lit { value }), _)) => held(value),
            Some((None, ty)) if self.model.null_by_option(ty) => Ok(PVal::StoredAbsent),
            _ => Err(Unread::Invalid(format!(
                "`{instance}` gives its field `{field}` no value and {of} declares no default \
                 for it: the value is unknown in the model, and {NO_UNKNOWN}"
            ))),
        }
    }

    /// The value spec evaluated for the field `field` of the instance
    /// `instance` of the system `of`, or why there is none.
    fn evaluated(&self, instance: &str, of: &str, field: &str) -> Result<&Json, Unread> {
        let stopped = |what: &str, e: &Stopped| {
            Unread::Invalid(format!(
                "the evaluation of {what} stopped at {}, {}: {}",
                e.node, e.code, e.message
            ))
        };
        let values = match self.state.get(instance) {
            None => {
                return Err(Unread::Unsupported(format!(
                    "`{instance}` is a {of}, a system, and the request carries no evaluated \
                     state of it"
                )));
            }
            Some(EvaluatedInstance::Stopped { error }) => {
                return Err(stopped(&format!("`{instance}`"), error));
            }
            Some(EvaluatedInstance::Values(values)) => values,
        };
        let found = match (values.params.get(field), values.state.get(field)) {
            (Some(_), Some(_)) => {
                return Err(Unread::Unsupported(format!(
                    "`{field}` names a param and a state field of {of}, and the path of a page \
                     tells the two not apart"
                )));
            }
            (Some(v), None) | (None, Some(v)) => v.as_ref(),
            (None, None) => match values.lets.get(field) {
                Some(EvaluatedLet::Value(v)) => Some(v),
                Some(EvaluatedLet::Stopped { error }) => {
                    return Err(stopped(&format!("`{field}` of `{instance}`"), error));
                }
                Some(EvaluatedLet::Unknown) | None => None,
            },
        };
        found.ok_or_else(|| is_unknown(instance, field))
    }
}

fn is_unknown(instance: &str, at: &str) -> Unread {
    Unread::Unknown(format!(
        "`{at}` of `{instance}` is unknown when the unit starts, and {NO_UNKNOWN}"
    ))
}

/// The first place in `value`, which stands at `at`, that is unknown: JSON
/// `null`, where the value `null` of the language has a kind.
fn unknown(value: &Json, at: &str) -> Option<String> {
    if value.is_null() {
        return Some(at.to_string());
    }
    let list = |name: &str| value[name].as_array().into_iter().flatten().enumerate();
    list("items")
        .find_map(|(i, v)| unknown(v, &format!("{at}[{i}]")))
        .or_else(|| {
            list("fields").find_map(|(_, f)| {
                let name = f["field"].as_str().unwrap_or_default();
                unknown(&f["value"], &format!("{at}.{name}"))
            })
        })
        .or_else(|| {
            list("entries").find_map(|(_, e)| {
                let key = e["key"]["value"].as_str().unwrap_or_default();
                unknown(&e["value"], &format!("{at}.{key}"))
            })
        })
}

/// A value of the model that a page does not show: the way to it from the
/// field that holds it, and why.
struct NotShown {
    at: String,
    why: Why,
}

enum Why {
    /// The kind of a value that has no form on a page.
    Kind(String),
    /// A value that is none of the type declared at its place.
    Other(String),
}

impl NotShown {
    fn kind(kind: impl Into<String>) -> Self {
        NotShown {
            at: String::new(),
            why: Why::Kind(kind.into()),
        }
    }

    fn other(why: String) -> Self {
        NotShown {
            at: String::new(),
            why: Why::Other(why),
        }
    }

    /// The same value, seen from what holds it at `step`.
    fn below(self, step: &str) -> Self {
        NotShown {
            at: format!("{step}{}", self.at),
            why: self.why,
        }
    }
}

impl Records<'_> {
    /// The value `v`, of the declared type `ty`, as a page reads it, or the
    /// place and the reason of a value a page does not show.
    fn page_value(&self, ir: &Ir<'_>, v: &v2::Value, ty: &TypeRef) -> Result<PVal, NotShown> {
        let ty = types::unwrap_option(ty);
        if let TypeRef::Named { name, .. } = ty
            && matches!(name.as_str(), "Map" | "Value")
        {
            return Err(NotShown::kind(name.clone()));
        }
        let unnamed = || TypeRef::named("");
        let kind = match v {
            v2::Value::Null => return Ok(PVal::StoredAbsent),
            v2::Value::List { items } => {
                let item = types::item(ty).unwrap_or_else(unnamed);
                let items = items.iter().enumerate().map(|(i, v)| {
                    self.page_value(ir, v, &item)
                        .map_err(|e| e.below(&format!("[{i}]")))
                });
                return Ok(PVal::list(items.collect::<Result<_, _>>()?));
            }
            v2::Value::Record { ty: name, fields } => {
                let of = match ty {
                    TypeRef::Named { name: declared, .. } if declared == name => ty.clone(),
                    _ => TypeRef::named(name),
                };
                let mut record = Vec::new();
                for f in fields {
                    let ty = types::field(ir, &of, &f.field).unwrap_or_else(unnamed);
                    let value = self.page_value(ir, &f.value, &ty);
                    let value = value.map_err(|e| e.below(&format!(".{}", f.field)))?;
                    record.push((f.field.as_str(), value));
                }
                return Ok(PVal::record(record));
            }
            v2::Value::Map { entries } => match self.a_struct(ty) {
                Some(decl) => return self.of_entries(ir, entries, ty, decl),
                None => "Map",
            },
            // One with more digits than a page compares is the text it is.
            v2::Value::Decimal { value } => {
                return Ok(match Numeral::written(value) {
                    Some(n) => PVal::Decimal(n),
                    None => PVal::text(value),
                });
            }
            v2::Value::Int { value, .. } if *value < 0 => return Ok(PVal::Below(*value)),
            v2::Value::Number { value } => match Real::of(*value) {
                Some(x) => return Ok(PVal::Number(x)),
                None => "number that is not finite",
            },
            v2::Value::Duration { .. } => "duration that is no whole number of milliseconds from 0",
            v2::Value::Time { .. } => "Time",
            v2::Value::Member { .. } => "member with a payload",
            v2::Value::Secret { .. } => "Secret",
            v2::Value::Bool { .. }
            | v2::Value::Int { .. }
            | v2::Value::String { .. }
            | v2::Value::Octets { .. }
            | v2::Value::Ref { .. } => "value",
        };
        Ok(match v2::step_value_of_v1(v) {
            Ok(Value::Bool { value }) => PVal::Bool(value),
            Ok(Value::Nat { value }) => PVal::Nat(value),
            Ok(Value::Duration { ms }) => PVal::Duration(ms),
            Ok(Value::Text { value }) => PVal::text(value),
            Ok(Value::Member { name }) => PVal::Member(name),
            Ok(Value::Ref { name }) => PVal::Instance(name.as_str().into()),
            _ => return Err(NotShown::kind(kind)),
        })
    }

    /// The declaration of the struct that `ty` names.
    fn a_struct(&self, ty: &TypeRef) -> Option<&v2::Type> {
        let TypeRef::Named { name, .. } = ty else {
            return None;
        };
        let decl = self.model.types.named(name)?;
        (decl.kind == v2::TypeKind::Struct).then_some(decl)
    }

    /// The record of the struct `decl`, the declared type `ty`, whose fields a
    /// map holds as its entries. A file of data gives a record so, and the run
    /// keeps it as it is where the unit puts it unchanged into another record
    /// (records/page-values-design.md §9.6).
    fn of_entries(
        &self,
        ir: &Ir<'_>,
        entries: &v2::Entries,
        ty: &TypeRef,
        decl: &v2::Type,
    ) -> Result<PVal, NotShown> {
        let of = &decl.name;
        let named = |e: &v2::MapEntry| match &e.key {
            v2::Value::String { value } => Some(value.clone()),
            _ => None,
        };
        let declared = |name: &str| decl.fields.iter().any(|f| f.name == name);
        if let Some(e) = entries
            .iter()
            .find(|e| !named(e).is_some_and(|n| declared(&n)))
        {
            let fields: Vec<&str> = decl.fields.iter().map(|f| f.name.as_str()).collect();
            return Err(NotShown::other(format!(
                "holds the entry `{}`, which is no field of {of}: it has {}",
                named(e).unwrap_or_else(|| e.key.canonical()),
                fields.join(", ")
            )));
        }
        let mut record = Vec::new();
        for f in &decl.fields {
            let value = match (entries.named(&f.name), &f.default) {
                (Some(v), _) | (None, Some(v2::Expr::Lit { value: v })) => v,
                (None, None) if self.model.null_by_option(&f.ty) => &v2::Value::Null,
                (None, _) => {
                    return Err(NotShown::other(format!(
                        "lacks the field `{}` of {of}",
                        f.name
                    )));
                }
            };
            let ty = types::field(ir, ty, &f.name).unwrap_or_else(|| TypeRef::named(""));
            let below = |e: NotShown| e.below(&format!(".{}", f.name));
            // The run compares a text of the file with no member of a closed
            // set, so a page that took it for one would show another branch.
            if let v2::Value::String { value } = value
                && types::is_closed(ir, &ty)
            {
                return Err(below(NotShown::other(format!(
                    "holds the text {value:?} where {} is declared, and a text is none of its \
                     members",
                    types::text(types::unwrap_option(&ty))
                ))));
            }
            record.push((
                f.name.as_str(),
                self.page_value(ir, value, &ty).map_err(below)?,
            ));
        }
        Ok(PVal::record(record))
    }
}
