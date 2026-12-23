//! The expressions of UI 0.6.x, written as expressions of systems/2.

use std::collections::{BTreeMap, BTreeSet};

use jsx_syntax::old::Expr;
use spec_model::{TypeRef, v2::Model};

/// The functions that every view unit has. An old page read a missing member
/// as null and an unknown value too (01 §10.20.6). It drew nothing for null,
/// took null for false under a test and for an empty list in a repetition;
/// systems/2 stops at each.
pub(super) const HELPERS: [&str; 3] = ["textOf", "truth", "itemsOf"];

/// What declares [`HELPERS`].
pub(super) const HELPER_TEXT: &str = r#"
/// The text of a value as the old page drew it: nothing of null, the items of a list with ", " between them.
#[takes_unknown([value])]
fn textOf(value: Any) -> String {
    if !known(value) {
        ""
    } else if type_of(value) == "list" {
        join_with(map(value, |item| str(item)), ", ")
    } else {
        str(value)
    }
}

/// Whether the old page drew what stands under a test: null is false.
#[takes_unknown([value])]
fn truth(value: Any) -> Bool { if known(value) { value } else { false } }

/// The items an old page repeated: none of null.
#[takes_unknown([value])]
fn itemsOf(value: Any) -> List<Any> { if known(value) { value } else { [] } }
"#;

/// What is known of the type of an expression.
#[derive(Clone, Copy, PartialEq)]
enum Kind {
    Text,
    Truth,
    Other,
}

/// The functions of the model by their names, each with the packages that
/// declare it.
pub(super) struct Functions(BTreeMap<String, Vec<(String, Kind)>>);

impl Functions {
    pub(super) fn of(model: Option<&Model>) -> Functions {
        let mut all: BTreeMap<String, Vec<(String, Kind)>> = BTreeMap::new();
        for f in model.iter().flat_map(|m| m.functions.iter()) {
            let Some(package) = &f.package else { continue };
            let kind = match &f.returns {
                TypeRef::Named { name, .. } if name == "String" => Kind::Text,
                TypeRef::Named { name, .. } if name == "Bool" => Kind::Truth,
                _ => Kind::Other,
            };
            let name = f.name.rsplit("::").next().unwrap_or(&f.name);
            all.entry(name.to_string())
                .or_default()
                .push((package.clone(), kind));
        }
        Functions(all)
    }
}

/// Writes expressions and keeps what they read.
pub(super) struct Printer<'a> {
    functions: &'a Functions,
    /// The local values, each written as `let_<name>`.
    pub(super) lets: BTreeSet<String>,
    /// The packages of the functions they call.
    pub(super) packages: BTreeSet<String>,
    /// What has no form in systems/2.
    pub(super) problems: Vec<String>,
}

impl<'a> Printer<'a> {
    pub(super) fn new(functions: &'a Functions) -> Printer<'a> {
        Printer {
            functions,
            lets: BTreeSet::new(),
            packages: BTreeSet::new(),
            problems: Vec::new(),
        }
    }

    /// The text that the old page drew of `e`.
    pub(super) fn text(&mut self, e: &Expr) -> String {
        match self.kind(e) {
            Kind::Text => self.value(e),
            _ => format!("textOf({})", self.open(e)),
        }
    }

    /// Whether the old page drew what stands under the test `e`.
    pub(super) fn truth(&mut self, e: &Expr) -> String {
        if let Expr::Not(inner) = e
            && let Expr::Not(e) = &**inner
        {
            return self.truth(e);
        }
        match self.kind(e) {
            Kind::Truth => self.value(e),
            _ => format!("truth({})", self.open(e)),
        }
    }

    /// The items that the old page repeated of `e`.
    pub(super) fn items(&mut self, e: &Expr) -> String {
        format!("itemsOf({})", self.open(e))
    }

    /// `e` for a place that takes an unknown value: a member that is missing
    /// stays one.
    fn open(&mut self, e: &Expr) -> String {
        match e {
            Expr::Field(of, name) => match &**of {
                Expr::Name(root) if root == "let" => {
                    self.lets.insert(name.clone());
                    format!("let_{name}")
                }
                of => format!("{}.{name}", self.base(of)),
            },
            Expr::Index(of, at) => format!("{}[{}]", self.base(of), self.value(at)),
            e => self.value(e),
        }
    }

    /// `e` before a member or an index.
    fn base(&mut self, e: &Expr) -> String {
        match e {
            Expr::Field(..) | Expr::Index(..) => self.open(e),
            e => self.operand(e),
        }
    }

    pub(super) fn value(&mut self, e: &Expr) -> String {
        match e {
            Expr::Name(name) | Expr::Number(name) => name.clone(),
            Expr::Text(text) => crate::text(text),
            Expr::Bool(value) => value.to_string(),
            Expr::Null => "null".to_string(),
            Expr::Not(e) => {
                let truth = self.truth(e);
                match **e {
                    Expr::Binary(..) | Expr::Not(_) => format!("!({truth})"),
                    _ => format!("!{truth}"),
                }
            }
            Expr::Negative(e) => format!("-{}", self.operand(e)),
            Expr::Binary(operator @ ("&&" | "||"), a, b) => {
                let mut side = |e: &Expr| match e {
                    Expr::Binary(inner, ..) if inner == operator => self.truth(e),
                    Expr::Binary("&&" | "||", ..) => format!("({})", self.truth(e)),
                    e => self.truth(e),
                };
                let (a, b) = (side(a), side(b));
                format!("{a} {operator} {b}")
            }
            Expr::Binary(operator, a, b) => {
                let a = match &**a {
                    Expr::Binary("+", ..) if *operator == "+" => self.value(a),
                    _ => self.operand(a),
                };
                format!("{a} {operator} {}", self.operand(b))
            }
            Expr::Field(of, _) if matches!(&**of, Expr::Name(root) if root == "let") => {
                self.open(e)
            }
            Expr::Field(..) | Expr::Index(..) => format!("default({}, null)", self.open(e)),
            Expr::Call(name, args) => self.call(name, args),
            Expr::List(items) => {
                let items: Vec<String> = items.iter().map(|e| self.value(e)).collect();
                format!("[{}]", items.join(", "))
            }
            Expr::Map(entries) => {
                let entries: Vec<String> = entries
                    .iter()
                    .map(|(key, e)| format!("{}: {}", crate::text(key), self.value(e)))
                    .collect();
                format!("{{{}}}", entries.join(", "))
            }
            Expr::Lambda(names, e) => format!("|{}| {}", names.join(", "), self.value(e)),
            Expr::Template(parts) => {
                let parts: Vec<String> = parts.iter().map(|e| self.text(e)).collect();
                match parts.as_slice() {
                    [] => "\"\"".to_string(),
                    parts => parts.join(" + "),
                }
            }
        }
    }

    fn operand(&mut self, e: &Expr) -> String {
        let written = self.value(e);
        let chosen = matches!(e, Expr::Call(name, _) if name == "if");
        match e {
            Expr::Binary(..) | Expr::Not(_) | Expr::Negative(_) | Expr::Template(_) => {
                format!("({written})")
            }
            _ if chosen => format!("({written})"),
            _ => written,
        }
    }

    fn call(&mut self, name: &str, args: &[Expr]) -> String {
        if let ("if", [test, then, otherwise]) = (name, args) {
            let (test, then) = (self.truth(test), self.value(then));
            return format!(
                "if {test} {{ {then} }} else {{ {} }}",
                self.value(otherwise)
            );
        }
        if name.starts_with(|c: char| c.is_ascii_uppercase()) {
            self.problems
                .push(format!("the component {name} is read as a value"));
        }
        match self.functions.0.get(name).map(Vec::as_slice) {
            Some([(package, _)]) => {
                self.packages.insert(package.clone());
            }
            Some(several) => {
                let packages: Vec<&str> = several.iter().map(|(p, _)| p.as_str()).collect();
                self.problems.push(format!(
                    "the function `{name}` stands in the packages {}, and an old call names none",
                    packages.join(", ")
                ));
            }
            // One of the library, or one that the check of the unit names.
            None => {}
        }
        let mut written = Vec::new();
        for (i, e) in args.iter().enumerate() {
            written.push(match (name, i) {
                ("default" | "known", 0) => self.open(e),
                _ => self.value(e),
            });
        }
        format!("{name}({})", written.join(", "))
    }

    fn kind(&self, e: &Expr) -> Kind {
        match e {
            Expr::Text(_) | Expr::Template(_) => Kind::Text,
            Expr::Bool(_) | Expr::Not(_) => Kind::Truth,
            Expr::Binary("+", a, b) if self.kind(a) == Kind::Text || self.kind(b) == Kind::Text => {
                Kind::Text
            }
            Expr::Binary("+" | "-" | "*" | "/", ..) => Kind::Other,
            Expr::Binary(..) => Kind::Truth,
            Expr::Call(name, args) => match (name.as_str(), args.as_slice()) {
                ("if", [_, a, b]) if self.kind(a) == self.kind(b) => self.kind(a),
                ("join_with" | "lower" | "replace" | "str" | "trim" | "type_of" | "upper", _) => {
                    Kind::Text
                }
                ("contains" | "ends_with" | "starts_with", _) => Kind::Truth,
                _ => match self.functions.0.get(name).map(Vec::as_slice) {
                    Some([(_, kind)]) => *kind,
                    _ => Kind::Other,
                },
            },
            _ => Kind::Other,
        }
    }
}
