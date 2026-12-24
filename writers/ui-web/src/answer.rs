//! The answer types of a page's HTTP uses (records/console-design.md D42):
//! the record type each answer names and every record type and closed set
//! its fields reach, with what the model declares for them. The runtime
//! decodes every answer by these declarations; it holds no decoder of its
//! own per type.
//!
//! In the live program's `types`, by qualified name: a record type
//! `{"fields": [{"name", "type", "required", "default"?}], "checks"?:
//! [{"clause", "test"}], "unchecked"?: [clause]}` with its fields in
//! declaration order, and a closed set `{"members": [name]}`. `type` is the
//! field's spec-model/1 TypeRef; `required` is false for an `Option` and for
//! a field with a default; `default` is the declared default in the form an
//! answer gives such a value (a text, a number, a Boolean, a member's name, a
//! list, an object for a map). The type's `check` clauses are compiled within
//! the expressions the runtime evaluates (field paths, text, natural and
//! Boolean literals, members, `==`, `!=`, `and`, `or`, `not`, `implies`,
//! `present`, `absent`, `unique` and `identity`, see [`test`]):
//! `checks` hold each clause's canonical text and its `test`, an expression
//! of the program the decoder holds every decoded record to; `unchecked`
//! lists by their canonical text the clauses outside them, which the decoder
//! does not hold (records/console-design.md D42).
//!
//! A system `{"system": true, "fields": [{"name", "type", "required", "of"}]}`
//! is the answer of a service that Spec builds of it: one instance, each of
//! its values tagged by its kind. `fields` are the names that the page reads
//! of it, `of` the part of the answer that holds each: `params`, `state` or
//! `lets` (records/console-design.md D227).

use std::collections::{BTreeMap, BTreeSet};

use serde_json::{Map, Value as Json, json};
use spec_model::{BinOp, Expr, Field, TypeDecl, TypeRef, Value, v2};

use crate::Refusal;
use crate::model::{Ir, Obj};
use crate::service::type_text;

/// What the runtime decodes an answer's values as.
const DECODED: &str = "Text, Natural, Decimal, Bool, Value (a tagged value of any kind), a closed \
                       set or an inline enum, a record type of the model, and Option, List and \
                       Map with Text keys of them";

/// The declared answer types of a page, by qualified name.
#[derive(Default)]
pub(crate) struct Answers {
    pub(crate) types: BTreeMap<String, Json>,
}

/// A record type the runtime decodes: one with fields, no type parameters
/// and no closed set.
fn is_record(decl: &TypeDecl) -> bool {
    decl.closed.is_empty() && decl.params.is_empty() && !decl.fields.is_empty()
}

/// The system `name` of the model, whose instances a service answers.
fn system<'m>(ir: &Ir<'m>, name: &str) -> Option<&'m v2::System> {
    let found = ir.records()?.model.systems.named(name)?;
    found.type_params.is_empty().then_some(found)
}

/// The part of an instance of `system`, as its service answers it, that holds
/// the value `name`.
fn part(system: &v2::System, name: &str) -> Result<&'static str, String> {
    let param = system.params.iter().any(|p| p.item.name == name);
    let state = system.state.iter().any(|f| f.item.name == name);
    match (param, state) {
        (true, true) => Err(
            "a param and a state field have this name, and the path of a page tells the two not \
             apart"
                .into(),
        ),
        (true, false) => Ok("params"),
        (false, true) => Ok("state"),
        (false, false) => Ok("lets"),
    }
}

impl Answers {
    /// Adds the answer type `answer` of the use `at`: `T` or `List<T>`, `T` a
    /// record type of the model, or a system, of whose instances the service
    /// answers one.
    pub(crate) fn add(
        &mut self,
        ir: &Ir<'_>,
        answer: &str,
        at: &Obj<'_, '_>,
    ) -> Result<(), Refusal> {
        let name = answer
            .strip_prefix("List<")
            .and_then(|s| s.strip_suffix('>'))
            .unwrap_or(answer);
        if system(ir, name).is_some() {
            if name != answer || at.bool("query")? != Some(true) {
                return Err(at.unsupported(format!(
                    "the answer type {answer}: of the system {name} a query reads one instance"
                )));
            }
            if at.member("values")? != Some("SpecModel2") {
                return Err(at.invalid(format!(
                    "the answer type {answer}: the values of an instance of a system are those \
                     of spec-model/2, so the use says `values: ui::ValueModel.SpecModel2`"
                )));
            }
            let empty = || json!({ "system": true, "fields": [] });
            self.types.entry(name.to_string()).or_insert_with(empty);
            return Ok(());
        }
        let decl = ir.type_decl(name).filter(|d| is_record(d)).ok_or_else(|| {
            at.unsupported(format!(
                "the answer type {answer}: the runtime decodes a record type of the model, or a \
                 List of one, by its declared fields"
            ))
        })?;
        self.record(ir, decl, answer, at)
    }

    /// Adds the names `read` that a page reads of the answer `answer` of the
    /// use `at` when it is a system. The page takes nothing else of an
    /// instance, so what else the system holds may be of any type.
    pub(crate) fn read(
        &mut self,
        ir: &Ir<'_>,
        answer: &str,
        read: &BTreeSet<&str>,
        at: &Obj<'_, '_>,
    ) -> Result<(), Refusal> {
        let (Some(system), Some(decl)) = (system(ir, answer), ir.type_decl(answer)) else {
            return Ok(());
        };
        for f in decl.fields.iter().filter(|f| read.contains(&*f.name)) {
            let mut field = self.field(ir, decl, f, answer, at)?;
            field["of"] = json!(part(system, &f.name).map_err(|why| {
                at.unsupported(format!(
                    "the answer type {answer}: the field `{}`: {why}",
                    f.name
                ))
            })?);
            if let Some(Json::Array(fields)) = self.types.get_mut(answer).map(|t| &mut t["fields"])
                && !fields.contains(&field)
            {
                fields.push(field);
            }
        }
        Ok(())
    }

    fn record(
        &mut self,
        ir: &Ir<'_>,
        decl: &TypeDecl,
        answer: &str,
        at: &Obj<'_, '_>,
    ) -> Result<(), Refusal> {
        if self.types.contains_key(&decl.name) {
            return Ok(());
        }
        // Reached: a type whose fields lead back to it ends here.
        self.types.insert(decl.name.clone(), Json::Null);
        let mut fields = Vec::new();
        for f in &decl.fields {
            fields.push(self.field(ir, decl, f, answer, at)?);
        }
        let mut out = Map::new();
        out.insert("fields".into(), json!(fields));
        let mut checks = Vec::new();
        let mut unchecked = Vec::new();
        for c in &decl.checks {
            match test(c) {
                Some(test) => checks.push(json!({ "clause": c.canonical(), "test": test })),
                None => unchecked.push(json!(c.canonical())),
            }
        }
        if !checks.is_empty() {
            out.insert("checks".into(), json!(checks));
        }
        if !unchecked.is_empty() {
            out.insert("unchecked".into(), json!(unchecked));
        }
        self.types.insert(decl.name.clone(), Json::Object(out));
        Ok(())
    }

    fn field(
        &mut self,
        ir: &Ir<'_>,
        owner: &TypeDecl,
        f: &Field,
        answer: &str,
        at: &Obj<'_, '_>,
    ) -> Result<Json, Refusal> {
        let fail = |why: String| {
            at.unsupported(format!(
                "the answer type {answer}: the field `{}` of {}: {why}",
                f.name, owner.name
            ))
        };
        if f.ty.signature().is_some() {
            return Err(fail("an event; an answer holds values only".into()));
        }
        if f.derived.is_some() {
            return Err(fail(
                "a derived field; an answer holds stored values".into(),
            ));
        }
        self.type_ref(ir, &f.ty, answer, at, &fail)?;
        let optional = matches!(&f.ty, TypeRef::Named { name, .. } if name == "Option");
        let mut out = Map::new();
        out.insert("name".into(), json!(f.name));
        out.insert(
            "type".into(),
            serde_json::to_value(&f.ty).expect("a TypeRef is JSON"),
        );
        // A declared `absent` (spec docs/records.md §2) is an Option's
        // default the answer gives by leaving the field out: no value to fill.
        let default = f.default.as_ref().filter(|d| !d.is_absent());
        out.insert("required".into(), json!(f.default.is_none() && !optional));
        if let Some(default) = default {
            let given = wire(default, &f.ty).ok_or_else(|| {
                fail(format!(
                    "its default {} has no form in an answer",
                    default.canonical()
                ))
            })?;
            out.insert("default".into(), given);
        }
        Ok(Json::Object(out))
    }

    fn type_ref(
        &mut self,
        ir: &Ir<'_>,
        ty: &TypeRef,
        answer: &str,
        at: &Obj<'_, '_>,
        fail: &dyn Fn(String) -> Refusal,
    ) -> Result<(), Refusal> {
        let TypeRef::Named { name, args } = ty else {
            return match ty {
                TypeRef::Enum { .. } => Ok(()),
                _ => Err(fail("an event; an answer holds values only".into())),
            };
        };
        match (name.as_str(), args.as_slice()) {
            // A Value is a tagged value of any kind (docs/contracts.md §1, The
            // type Value), which the runtime keeps as it is.
            ("Text" | "Natural" | "Decimal" | "Bool" | "Value", []) => Ok(()),
            ("Option" | "List", [item]) => self.type_ref(ir, item, answer, at, fail),
            (
                "Map",
                [
                    TypeRef::Named {
                        name: key,
                        args: none,
                    },
                    value,
                ],
            ) if key == "Text" && none.is_empty() => self.type_ref(ir, value, answer, at, fail),
            (_, []) => match ir.type_decl(name) {
                Some(d) if !d.closed.is_empty() => {
                    self.types
                        .entry(d.name.clone())
                        .or_insert_with(|| json!({ "members": d.closed }));
                    Ok(())
                }
                Some(d) if is_record(d) && system(ir, name).is_none() => {
                    self.record(ir, d, answer, at)
                }
                _ => Err(unknown(ty, fail)),
            },
            _ => Err(unknown(ty, fail)),
        }
    }
}

/// A check clause as an expression of the program, the root of each field
/// path a field of the record it checks; none for a clause outside the
/// expressions the runtime evaluates. `present(x)` and `absent(x)` are
/// decided on a decoded record, whose fields are decoded or absent, never
/// unknown; `unique(l)` holds when no two items of `l` are equal;
/// `identity(f)` is `{"identity": path}`, which the decoder holds as
/// `present(f)` on a record and as distinct values of `f` across each list
/// of records of the type.
fn test(clause: &Expr) -> Option<Json> {
    Some(match clause {
        Expr::Field { path } => json!({ "p": path.split('.').collect::<Vec<_>>() }),
        Expr::Member { name } => json!({ "m": name }),
        Expr::Lit { value } => match value {
            Value::Text { value } => json!({ "v": value }),
            Value::Nat { value } => json!({ "n": value.to_string() }),
            Value::Bool { value } => json!({ "v": value }),
            Value::Member { name } => json!({ "m": name }),
            Value::Duration { .. } | Value::Ref { .. } | Value::List { .. } | Value::Absent => {
                return None;
            }
        },
        Expr::Not { expr } => json!({ "not": test(expr)? }),
        Expr::Binary { op, left, right } => {
            let op = match op {
                BinOp::Eq => "eq",
                BinOp::Ne => "ne",
                BinOp::And => "and",
                BinOp::Or => "or",
                BinOp::Implies => "implies",
                _ => return None,
            };
            json!({ op: [test(left)?, test(right)?] })
        }
        Expr::Call { func, args } => match (func.as_str(), args.as_slice()) {
            ("present" | "absent" | "unique", [arg]) => json!({ func: test(arg)? }),
            ("identity", [Expr::Field { path }]) => {
                json!({ "identity": { "p": path.split('.').collect::<Vec<_>>() } })
            }
            _ => return None,
        },
        Expr::Fact { .. }
        | Expr::List { .. }
        | Expr::Quant { .. }
        | Expr::Var { .. }
        | Expr::Instances { .. }
        | Expr::Index { .. } => return None,
    })
}

fn unknown(ty: &TypeRef, fail: &dyn Fn(String) -> Refusal) -> Refusal {
    fail(format!(
        "its type {} is none the runtime decodes from an answer ({DECODED})",
        type_text(ty)
    ))
}

/// A declared default in the form an answer gives a value of `ty`.
fn wire(value: &Value, ty: &TypeRef) -> Option<Json> {
    if let TypeRef::Named { name, args } = ty
        && name == "Option"
    {
        return wire(value, args.first()?);
    }
    match value {
        Value::Text { value } => Some(json!(value)),
        Value::Nat { value } => Some(json!(value)),
        Value::Bool { value } => Some(json!(value)),
        Value::Member { name } => Some(json!(name)),
        Value::List { items } => {
            let TypeRef::Named { name, args } = ty else {
                return None;
            };
            match (name.as_str(), args.as_slice()) {
                ("List", [item]) => items
                    .iter()
                    .map(|i| wire(i, item))
                    .collect::<Option<Vec<_>>>()
                    .map(Json::Array),
                ("Map", [_, v]) => {
                    let mut out = Map::new();
                    for entry in items {
                        let Value::List { items: pair } = entry else {
                            return None;
                        };
                        let [Value::Text { value: key }, val] = pair.as_slice() else {
                            return None;
                        };
                        out.insert(key.clone(), wire(val, v)?);
                    }
                    Some(Json::Object(out))
                }
                _ => None,
            }
        }
        Value::Duration { .. } | Value::Ref { .. } | Value::Absent => None,
    }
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
    fn a_default_takes_the_form_an_answer_gives_its_value() {
        let text = named("Text", vec![]);
        let list = named("List", vec![text.clone()]);
        let map = named("Map", vec![text.clone(), text.clone()]);
        let t = |v: &str| Value::Text { value: v.into() };
        assert_eq!(wire(&t(""), &text), Some(json!("")));
        assert_eq!(
            wire(&Value::Nat { value: u64::MAX }, &named("Natural", vec![])),
            Some(json!(u64::MAX))
        );
        assert_eq!(
            wire(
                &Value::Member { name: "Low".into() },
                &named("Priority", vec![])
            ),
            Some(json!("Low"))
        );
        assert_eq!(
            wire(
                &Value::List {
                    items: vec![t("a")]
                },
                &list
            ),
            Some(json!(["a"]))
        );
        let pair = Value::List {
            items: vec![t("title"), t("\"x\"")],
        };
        assert_eq!(
            wire(&Value::List { items: vec![pair] }, &map),
            Some(json!({ "title": "\"x\"" }))
        );
        assert_eq!(
            wire(&t("a"), &named("Option", vec![text.clone()])),
            Some(json!("a"))
        );
        assert_eq!(wire(&Value::Duration { ms: 5 }, &text), None);
        assert_eq!(wire(&Value::Ref { name: "x".into() }, &text), None);
    }
}
