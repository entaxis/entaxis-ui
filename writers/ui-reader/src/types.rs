//! The model a reader request carries, as the resolver reads it
//! (records/spec-0.3.md): `spec-model/1` over `spec-plugin/2`, or
//! `spec-model/2` over the draft `spec-plugin/4` (spec `docs/plugins.md`
//! §6.7, schema `crates/protocol/schemas/4/reader-request.schema.json`).
//! The `spec-model/1` reading stays until the switch.
//!
//! The resolver needs the instances (`spec-model/1`'s `Instance` in both
//! versions: a `spec-model/2` instance holds values of `spec-model/2`, B2f,
//! which spec's `v2::step_value_of_v1` gives as `spec-model/1`'s, a value
//! without such a form left out, so a name it would give is not found and
//! the resolver says so) and, per type name, its type parameters and its shape: the
//! members of a closed set, the fields of a record with their types (an
//! event having none), or the base of an alias. What it reads of
//! `spec-model/2`:
//!
//! - `types`: an `enum`'s `members` (a closed set, the lifted inline enums
//!   among them, G6), a `struct`'s `params` and `fields`, a field's `default`
//!   when it is a literal, an `alias`'s `base` (`Natural`, `natural`, G17);
//! - `systems`: `params`, `state` and `lets` as fields, `operations` as
//!   events or queries, neither of which holds a value;
//! - `instances`.
//!
//! The built-in types and the kinds comparisons tell apart are each
//! version's: `Text`, `Natural`, `Decimal`, `Value` in `spec-model/1`;
//! `String`, `Int`, `Number`, `decimal`, `Time`, `Url`, `Secret`, `Any` in
//! `spec-model/2`, where `Int`, `Number` and `decimal` compare as numbers
//! (C6).

use std::borrow::Cow;
use std::collections::BTreeMap;

use spec_model::v2;
use spec_model::{Assignment, BUILTIN_TYPES, Instance, Model, TypeRef, Value};

/// Which model a request carries.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Version {
    V1,
    V2,
}

/// A declared type: its type parameters, its shape and the values its fields
/// have where an instance assigns none, by the field.
pub(crate) struct Decl {
    pub params: Vec<String>,
    pub shape: Shape,
    defaults: BTreeMap<String, Value>,
}

/// Only a data field is a readable value (D170). Both model versions
/// distinguish an event from a query whose answer needs execution.
pub(crate) enum FieldKind {
    Data(TypeRef),
    Event,
    Query,
}

pub(crate) enum Shape {
    /// A closed set (an enum) and its members.
    Members(Vec<String>),
    /// Members of a struct or system in declaration order.
    Record(Vec<(String, FieldKind)>),
    /// An alias of a base type.
    Alias(TypeRef),
}

/// The built-in types of `spec-model/2` without type arguments (systems/N
/// def §4).
const BUILTIN_V2: &[&str] = &[
    "Bool", "String", "Int", "Number", "decimal", "Duration", "Time", "Path", "Url", "Digest",
    "Secret", "Any",
];

/// What the members of a type are, for a bare name compared with it.
pub(crate) enum Members {
    /// A value of any kind: any name may be a member of it.
    Unknown,
    /// A closed set or an inline enum.
    Of(Vec<String>),
    /// A type without members.
    None,
}

pub(crate) struct Types<'a> {
    pub instances: Cow<'a, [Instance]>,
    decls: BTreeMap<String, Decl>,
    pub version: Version,
}

impl<'a> Types<'a> {
    pub(crate) fn of_v1(model: &'a Model) -> Types<'a> {
        let decls = model
            .types
            .iter()
            .map(|d| {
                let shape = if d.is_closed_set() {
                    Shape::Members(d.closed.clone())
                } else {
                    Shape::Record(
                        d.fields
                            .iter()
                            .map(|f| {
                                let kind = if f.query {
                                    FieldKind::Query
                                } else if f.ty.signature().is_some() {
                                    FieldKind::Event
                                } else {
                                    FieldKind::Data(f.ty.clone())
                                };
                                (f.name.clone(), kind)
                            })
                            .collect(),
                    )
                };
                let defaults = d
                    .fields
                    .iter()
                    .filter_map(|f| Some((f.name.clone(), f.default.clone()?)))
                    .collect();
                let decl = Decl {
                    params: d.params.clone(),
                    shape,
                    defaults,
                };
                (d.name.clone(), decl)
            })
            .collect();
        Types {
            instances: Cow::Borrowed(&model.instances),
            decls,
            version: Version::V1,
        }
    }

    pub(crate) fn of_v2(model: &'a v2::Model) -> Types<'a> {
        let mut decls = BTreeMap::new();
        for t in &model.types {
            let shape = match t.kind {
                v2::TypeKind::Enum => {
                    Shape::Members(t.members.iter().map(|m| m.name.clone()).collect())
                }
                v2::TypeKind::Struct => Shape::Record(
                    t.fields
                        .iter()
                        .map(|f| (f.name.clone(), FieldKind::Data(f.ty.clone())))
                        .collect(),
                ),
                v2::TypeKind::Alias => match &t.base {
                    Some(base) => Shape::Alias(base.clone()),
                    None => Shape::Record(Vec::new()),
                },
            };
            let defaults = t
                .fields
                .iter()
                .filter_map(|f| Some((f.name.clone(), literal(f.default.as_ref()?)?)))
                .collect();
            let decl = Decl {
                params: t.params.clone(),
                shape,
                defaults,
            };
            decls.insert(t.name.clone(), decl);
        }
        for s in &model.systems {
            let mut fields: Vec<(String, FieldKind)> = Vec::new();
            fields.extend(
                s.params
                    .iter()
                    .map(|p| (p.item.name.clone(), FieldKind::Data(p.item.ty.clone()))),
            );
            fields.extend(
                s.state
                    .iter()
                    .map(|f| (f.item.name.clone(), FieldKind::Data(f.item.ty.clone()))),
            );
            fields.extend(
                s.lets
                    .iter()
                    .map(|l| (l.item.name.clone(), FieldKind::Data(l.item.ty.clone()))),
            );
            fields.extend(s.operations.iter().map(|o| {
                let kind = match o.item.kind {
                    v2::OperationKind::Command => FieldKind::Event,
                    v2::OperationKind::Query => FieldKind::Query,
                };
                (o.item.name.clone(), kind)
            }));
            // A generic system's type parameters (G7, decided A).
            let decl = Decl {
                params: s.type_params.clone(),
                shape: Shape::Record(fields),
                // The reader reads no value of a system's instance.
                defaults: BTreeMap::new(),
            };
            decls.insert(s.name.clone(), decl);
        }
        let instances = model
            .instances
            .iter()
            .map(|i| Instance {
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
            })
            .collect();
        Types {
            instances: Cow::Owned(instances),
            decls,
            version: Version::V2,
        }
    }

    /// The type a component's frontmatter or an instance of the IR writes
    /// (`spec 0.1` text: the reader's units and the IR are `spec 0.1`
    /// until G8) as the model names it: in `spec-model/2` with the names
    /// spec's `embed` gives the built-in types of `spec 0.1` (`Text` is
    /// `String`, `Decimal` `decimal`, `Value` `Any`; `Natural` the alias the
    /// model declares), in `spec-model/1` as written.
    pub(crate) fn surface(&self, ty: TypeRef) -> TypeRef {
        if self.version == Version::V1 {
            return ty;
        }
        match ty {
            TypeRef::Named { name, args } => TypeRef::Named {
                name: match name.as_str() {
                    "Text" => "String".into(),
                    "Decimal" => "decimal".into(),
                    "Value" => "Any".into(),
                    _ => name,
                },
                args: args.into_iter().map(|a| self.surface(a)).collect(),
            },
            other => other,
        }
    }

    pub(crate) fn decl(&self, name: &str) -> Option<&Decl> {
        self.decls.get(name)
    }

    /// The value of `field` of `i`: assigned, else the default its type
    /// declares, as the writer reads it (records/console-design.md D198).
    pub(crate) fn value<'s>(&'s self, i: &'s Instance, field: &str) -> Option<&'s Value> {
        i.values
            .iter()
            .find(|a| a.field == field)
            .map(|a| &a.value)
            .or_else(|| self.decl(&i.ty)?.defaults.get(field))
    }

    /// A built-in type without type arguments.
    pub(crate) fn is_builtin(&self, name: &str) -> bool {
        match self.version {
            Version::V1 => BUILTIN_TYPES.contains(&name),
            Version::V2 => BUILTIN_V2.contains(&name),
        }
    }

    /// The number of type arguments `name` takes, if it names a type.
    pub(crate) fn arity(&self, name: &str) -> Option<usize> {
        match name {
            "List" | "Set" | "Option" => Some(1),
            "Stream" if self.version == Version::V2 => Some(1),
            "Map" => Some(2),
            b if self.is_builtin(b) => Some(0),
            _ => self.decl(name).map(|d| d.params.len()),
        }
    }

    /// The type of a text literal.
    pub(crate) fn text(&self) -> TypeRef {
        TypeRef::named(self.text_class())
    }

    /// The type of a natural literal.
    pub(crate) fn natural(&self) -> TypeRef {
        TypeRef::named(match self.version {
            Version::V1 => "Natural",
            Version::V2 => "Int",
        })
    }

    /// The type of a decimal literal (records/console-design.md D148).
    pub(crate) fn decimal(&self) -> TypeRef {
        TypeRef::named(match self.version {
            Version::V1 => "Decimal",
            Version::V2 => "decimal",
        })
    }

    /// The kind of a text, as [`Types::class`] names it.
    pub(crate) fn text_class(&self) -> &'static str {
        match self.version {
            Version::V1 => "Text",
            Version::V2 => "String",
        }
    }

    /// A value of any kind: `Value`, `Any`.
    pub(crate) fn is_any(&self, name: &str) -> bool {
        name == match self.version {
            Version::V1 => "Value",
            Version::V2 => "Any",
        }
    }

    /// The members a bare name compared with a value of `ty` may name.
    pub(crate) fn members(&self, ty: &TypeRef) -> Members {
        match unwrap_option(ty) {
            TypeRef::Enum { members } => Members::Of(members.clone()),
            TypeRef::Named { name, .. } if self.is_any(name) => Members::Unknown,
            TypeRef::Named { name, .. } => match self.decl(name).map(|d| &d.shape) {
                Some(Shape::Members(m)) => Members::Of(m.clone()),
                Some(Shape::Alias(base)) => self.members(&base.clone()),
                _ => Members::None,
            },
            TypeRef::Signature { .. } => Members::None,
        }
    }

    /// The kind of a value of `ty` as comparisons tell them apart (values
    /// of different kinds are unequal); none for a value of any kind.
    pub(crate) fn class(&self, ty: &TypeRef) -> Option<String> {
        match unwrap_option(ty) {
            TypeRef::Named { name, .. } if self.is_any(name) => None,
            TypeRef::Named { name, .. } => match (self.version, name.as_str()) {
                (Version::V1, "Text" | "Path" | "Digest") => Some("Text".into()),
                (
                    Version::V1,
                    "Bool" | "Natural" | "Decimal" | "Duration" | "List" | "Set" | "Map",
                ) => Some(name.clone()),
                (Version::V2, "String" | "Path" | "Url" | "Digest") => Some("String".into()),
                (Version::V2, "Int" | "Number" | "decimal") => Some("number".into()),
                (
                    Version::V2,
                    "Bool" | "Duration" | "Time" | "List" | "Set" | "Stream" | "Map" | "Secret",
                ) => Some(name.clone()),
                _ => match self.decl(name).map(|d| &d.shape) {
                    Some(Shape::Members(_)) => Some(format!("member of {name}")),
                    Some(Shape::Alias(base)) => self.class(&base.clone()),
                    _ => Some(name.clone()),
                },
            },
            TypeRef::Enum { members } => Some(format!("member of {}", members.join(" | "))),
            TypeRef::Signature { .. } => Some("event".into()),
        }
    }

    /// Whether a value of the type `given` is of the kind `wanted` asks for,
    /// and what a list, a set or a map holds likewise. A type of any kind
    /// takes each, and so does one that the model does not tell. A record in
    /// a list stands for one of another name: the writer reads its fields, as
    /// for the points of a line (records/console-design.md D219).
    pub(crate) fn takes(&self, wanted: &TypeRef, given: &TypeRef) -> bool {
        let (wanted, given) = (self.plain(wanted), self.plain(given));
        let (Some(a), Some(b)) = (self.class(wanted), self.class(given)) else {
            return true;
        };
        if a != b {
            return false;
        }
        let held = |ty: &'_ TypeRef| match ty {
            TypeRef::Named { name, args } if matches!(name.as_str(), "List" | "Set" | "Map") => {
                args.clone()
            }
            _ => Vec::new(),
        };
        let (wanted, given) = (held(wanted), held(given));
        let record = |ty: &TypeRef| match self.plain(ty) {
            TypeRef::Named { name, .. } => {
                matches!(self.decl(name).map(|d| &d.shape), Some(Shape::Record(_)))
            }
            _ => false,
        };
        let fits = |(w, g): (&TypeRef, &TypeRef)| (record(w) && record(g)) || self.takes(w, g);
        wanted.iter().zip(&given).all(fits)
    }

    /// The type `ty` without its option and behind its aliases.
    fn plain<'t>(&'t self, ty: &'t TypeRef) -> &'t TypeRef {
        let ty = unwrap_option(ty);
        match ty {
            TypeRef::Named { name, .. } => match self.decl(name).map(|d| &d.shape) {
                Some(Shape::Alias(base)) => self.plain(base),
                _ => ty,
            },
            _ => ty,
        }
    }
}

/// The value of a default of `spec-model/2` as `spec-model/1` holds it. A
/// default of the IR is a literal; the reader has no value for another one.
fn literal(e: &v2::Expr) -> Option<Value> {
    match e {
        v2::Expr::Lit { value } => v2::step_value_of_v1(value).ok(),
        _ => None,
    }
}

pub(crate) fn unwrap_option(ty: &TypeRef) -> &TypeRef {
    match ty {
        TypeRef::Named { name, args } if name == "Option" && args.len() == 1 => {
            unwrap_option(&args[0])
        }
        other => other,
    }
}
