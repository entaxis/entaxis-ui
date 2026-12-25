//! Reading the instances of the entaxis-ui IR out of a checked model: each
//! record by its instance name, a field's assigned value or else its declared
//! default, and a refusal that names the instance and points at its span.

use std::collections::HashMap;
use std::sync::LazyLock;

use spec_model::{Field, Instance, Model, Span, TypeDecl, TypeRef, Value};

use crate::evaluated::Records;
use crate::{Refusal, types};

/// The types of the IR that the writer names itself: the scope of a Query
/// (`.model/live.spec`), the points of a Line (`.model/ir.spec`) and a system
/// as the model declares it (`.model/facts.spec`). A unit names them as text
/// alone, so spec, which gives the writer what the unit refers to, leaves
/// them out when the IR is an installed package. Here are the fields a page
/// reads.
static OWN: LazyLock<[TypeDecl; 5]> = LazyLock::new(|| {
    let named = |text: &str| types::parse(text).expect("a type of the IR");
    let decl = |name: &str, params: &[&str], fields: Vec<(&str, TypeRef)>| TypeDecl {
        name: name.into(),
        package: Some("ui".into()),
        params: params.iter().map(|p| (*p).to_string()).collect(),
        fields: fields
            .into_iter()
            .map(|(name, ty)| Field {
                name: name.into(),
                ty,
                scope: false,
                query: false,
                derived: None,
                default: None,
            })
            .collect(),
        ..TypeDecl::default()
    };
    let phases = ["Loading", "Ready", "Failed", "Disposed"];
    let phase = TypeRef::Enum {
        members: phases.map(String::from).to_vec(),
    };
    [
        decl(
            "ui::Loaded",
            &["T"],
            vec![
                ("phase", phase),
                ("data", named("Option<T>")),
                ("error", named("Text")),
            ],
        ),
        decl(
            "ui::Point",
            &[],
            vec![("at", named("Value")), ("value", named("Option<Value>"))],
        ),
        decl(
            "ui::System",
            &[],
            vec![
                ("key", named("Text")),
                ("name", named("Text")),
                ("summary", named("Option<Text>")),
                ("variant", named("Option<Text>")),
                ("parameters", named("List<ui::DeclaredParameter>")),
                ("scenarios", named("List<Text>")),
            ],
        ),
        decl(
            "ui::DeclaredParameter",
            &[],
            vec![
                ("name", named("Text")),
                ("label", named("Text")),
                ("summary", named("Option<Text>")),
                ("value", named("ui::Quantity")),
                ("source", named("Option<Text>")),
                ("changed", named("Bool")),
            ],
        ),
        decl(
            "ui::Quantity",
            &[],
            vec![
                ("value", named("Text")),
                ("unit", named("Text")),
                ("text", named("Text")),
            ],
        ),
    ]
});

/// The instances and record types of a model, by name.
pub(crate) struct Ir<'m> {
    model: &'m Model,
    instances: HashMap<&'m str, &'m Instance>,
    types: HashMap<&'m str, &'m TypeDecl>,
    records: Option<Records<'m>>,
}

impl<'m> Ir<'m> {
    pub(crate) fn new(model: &'m Model) -> Self {
        Ir::over(model, None)
    }

    /// The IR of `model` with the records of the request it was read from, a
    /// request of `spec-plugin/4`.
    pub(crate) fn over(model: &'m Model, records: Option<Records<'m>>) -> Self {
        Ir {
            model,
            records,
            instances: model
                .instances
                .iter()
                .map(|i| (i.name.as_str(), i))
                .collect(),
            // A declaration of the model stands before the writer's own.
            types: OWN
                .iter()
                .chain(&model.types)
                .map(|t| (t.name.as_str(), t))
                .collect(),
        }
    }

    /// Holds a type of the model that has the name of one of the writer's own
    /// ([`OWN`]) to its fields: a page would read another type in its place.
    pub(crate) fn own_types(&self) -> Result<(), Refusal> {
        for own in OWN.iter() {
            let name = own.name.as_str();
            let held = self.types[name];
            let other = own
                .fields
                .iter()
                .find(|f| held.field(&f.name).is_none_or(|h| h.ty != f.ty));
            if let Some(f) = other {
                return Err(Refusal::invalid(
                    format!(
                        "the type {name} of this unit declares no field `{}` of the type {}: it \
                         is no {name} of entaxis-ui, whose name the writer reads it by",
                        f.name,
                        types::text(&f.ty)
                    ),
                    self.model.spans.get(&format!("type:{name}")).cloned(),
                ));
            }
        }
        Ok(())
    }

    pub(crate) fn span(&self, instance: &str) -> Option<Span> {
        self.model
            .spans
            .get(&format!("instance:{instance}"))
            .cloned()
    }

    /// The instance `name`, which must be a record of the IR type `ty`
    /// (`ui::Body`).
    pub(crate) fn obj(&self, name: &str, ty: &str) -> Result<Obj<'m, '_>, Refusal> {
        let Some(inst) = self.instances.get(name) else {
            return Err(Refusal::invalid(
                format!("no instance `{name}`, which a {ty} is expected to be"),
                None,
            ));
        };
        if inst.ty != ty {
            return Err(Refusal::invalid(
                format!("`{name}` is a {}, where a {ty} is expected", inst.ty),
                self.span(name),
            ));
        }
        let Some(decl) = self.types.get(ty) else {
            return Err(Refusal::invalid(
                format!("the model declares no type {ty}"),
                self.span(name),
            ));
        };
        Ok(Obj {
            ir: self,
            inst,
            decl,
        })
    }

    /// The declaration of the type `name`, a qualified name as the model's
    /// type references give it (`ui::TraceLine`).
    pub(crate) fn type_decl(&self, name: &str) -> Option<&'m TypeDecl> {
        self.types.get(name).copied()
    }

    /// The records with their evaluated values, none over `spec-plugin/3`.
    pub(crate) fn records(&self) -> Option<Records<'m>> {
        self.records
    }

    /// The model the records are read from.
    pub(crate) fn model(&self) -> &'m Model {
        self.model
    }

    /// The instance `name`, a qualified name as the model's references give
    /// it (`gov::roadmap`), of any type.
    pub(crate) fn instance(&self, name: &str) -> Option<&'m Instance> {
        self.instances.get(name).copied()
    }

    /// Every instance of the type `ty`, in the model's order.
    pub(crate) fn of_type(&self, ty: &str) -> Vec<Obj<'m, '_>> {
        let Some(decl) = self.types.get(ty) else {
            return Vec::new();
        };
        self.model
            .instances
            .iter()
            .filter(|i| i.ty == ty)
            .map(|inst| Obj {
                ir: self,
                inst,
                decl,
            })
            .collect()
    }
}

/// One record of the IR.
pub(crate) struct Obj<'m, 'i> {
    ir: &'i Ir<'m>,
    inst: &'m Instance,
    decl: &'m TypeDecl,
}

impl<'m, 'i> Obj<'m, 'i> {
    pub(crate) fn name(&self) -> &'m str {
        &self.inst.name
    }

    /// The name of this record's IR type (`ui::Query`).
    pub(crate) fn type_name(&self) -> &'m str {
        &self.decl.name
    }

    /// The package of the unit that declares this record, none for the root
    /// package.
    pub(crate) fn package(&self) -> Option<&'m str> {
        self.inst.package.as_deref()
    }

    /// The model this record is read from.
    pub(crate) fn ir(&self) -> &'i Ir<'m> {
        self.ir
    }

    pub(crate) fn span(&self) -> Option<Span> {
        self.ir.span(&self.inst.name)
    }

    /// A refusal of class `invalid` at this record.
    pub(crate) fn invalid(&self, what: impl AsRef<str>) -> Refusal {
        Refusal::invalid(
            format!("{} `{}`: {}", self.decl.name, self.inst.name, what.as_ref()),
            self.span(),
        )
    }

    /// A refusal with the code `code` at this record (`dev-route`).
    pub(crate) fn refuse(&self, code: &'static str, what: impl AsRef<str>) -> Refusal {
        Refusal {
            code,
            message: format!("{} `{}`: {}", self.decl.name, self.inst.name, what.as_ref()),
            span: self.span(),
        }
    }

    /// A refusal of class `unsupported` at this record.
    pub(crate) fn unsupported(&self, what: impl AsRef<str>) -> Refusal {
        Refusal::unsupported(
            format!("{} `{}`: {}", self.decl.name, self.inst.name, what.as_ref()),
            self.span(),
        )
    }

    /// The value of `field`: assigned, else the declared default; none
    /// where either is `absent`, the known absence of an Option's value
    /// (spec docs/records.md §2).
    pub(crate) fn value(&self, field: &str) -> Option<&'m Value> {
        self.inst
            .values
            .iter()
            .find(|a| a.field == field)
            .map(|a| &a.value)
            .or_else(|| self.decl.field(field).and_then(|f| f.default.as_ref()))
            .filter(|v| !v.is_absent())
    }

    pub(crate) fn has(&self, field: &str) -> bool {
        self.value(field).is_some()
    }

    fn wrong(&self, field: &str, expected: &str) -> Refusal {
        self.invalid(format!("field `{field}` holds no {expected}"))
    }

    pub(crate) fn text(&self, field: &str) -> Result<Option<&'m str>, Refusal> {
        match self.value(field) {
            None => Ok(None),
            Some(Value::Text { value }) => Ok(Some(value)),
            Some(_) => Err(self.wrong(field, "text")),
        }
    }

    pub(crate) fn req_text(&self, field: &str) -> Result<&'m str, Refusal> {
        self.text(field)?
            .ok_or_else(|| self.invalid(format!("field `{field}` is absent")))
    }

    pub(crate) fn member(&self, field: &str) -> Result<Option<&'m str>, Refusal> {
        match self.value(field) {
            None => Ok(None),
            Some(Value::Member { name }) => Ok(Some(name)),
            Some(_) => Err(self.wrong(field, "member")),
        }
    }

    pub(crate) fn req_member(&self, field: &str) -> Result<&'m str, Refusal> {
        self.member(field)?
            .ok_or_else(|| self.invalid(format!("field `{field}` is absent")))
    }

    pub(crate) fn bool(&self, field: &str) -> Result<Option<bool>, Refusal> {
        match self.value(field) {
            None => Ok(None),
            Some(Value::Bool { value }) => Ok(Some(*value)),
            Some(_) => Err(self.wrong(field, "Boolean")),
        }
    }

    pub(crate) fn nat(&self, field: &str) -> Result<Option<u64>, Refusal> {
        match self.value(field) {
            None => Ok(None),
            Some(Value::Nat { value }) => Ok(Some(*value)),
            Some(_) => Err(self.wrong(field, "natural")),
        }
    }

    pub(crate) fn duration(&self, field: &str) -> Result<Option<u64>, Refusal> {
        match self.value(field) {
            None => Ok(None),
            Some(Value::Duration { ms }) => Ok(Some(*ms)),
            Some(_) => Err(self.wrong(field, "duration")),
        }
    }

    pub(crate) fn reference(&self, field: &str) -> Result<Option<&'m str>, Refusal> {
        match self.value(field) {
            None => Ok(None),
            Some(Value::Ref { name }) => Ok(Some(name)),
            Some(_) => Err(self.wrong(field, "instance")),
        }
    }

    pub(crate) fn req_reference(&self, field: &str) -> Result<&'m str, Refusal> {
        self.reference(field)?
            .ok_or_else(|| self.invalid(format!("field `{field}` is absent")))
    }

    /// The instances a list field names.
    pub(crate) fn references(&self, field: &str) -> Result<Vec<&'m str>, Refusal> {
        self.items(field)?
            .iter()
            .map(|v| match v {
                Value::Ref { name } => Ok(name.as_str()),
                _ => Err(self.wrong(field, "list of instances")),
            })
            .collect()
    }

    /// The texts a list field holds.
    pub(crate) fn texts(&self, field: &str) -> Result<Vec<&'m str>, Refusal> {
        self.items(field)?
            .iter()
            .map(|v| match v {
                Value::Text { value } => Ok(value.as_str()),
                _ => Err(self.wrong(field, "list of texts")),
            })
            .collect()
    }

    /// The items of a list field, its declared default where the record
    /// assigns none. A field with neither is refused: the model asks for its
    /// value (records/console-design.md D198).
    fn items(&self, field: &str) -> Result<&'m [Value], Refusal> {
        match self.value(field) {
            None => Err(self.invalid(format!("field `{field}` is absent"))),
            Some(Value::List { items }) => Ok(items),
            Some(_) => Err(self.wrong(field, "list")),
        }
    }
}
