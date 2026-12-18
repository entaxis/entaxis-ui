//! Names resolved against the model a request carries (S-4,
//! records/console-design.md D62): `ReaderRequest.model` is the checked
//! model of the `--with` sources the units join (spec `docs/plugins.md`
//! §6.2, §6.5), so the reader resolves the names of a component against what
//! its units will be checked with and reports what does not resolve at the
//! JSX position, as an error `jsx-invalid` that writes nothing (D9).
//!
//! What resolves:
//!
//! - a parameter's type: every name in it is a built-in type or a type of
//!   the model, with as many arguments as it takes;
//! - a call's tag: an input component, else a `ui::Component` of the model
//!   whose `symbol` is the tag (the kit's units among the `--with` sources);
//!   each attribute names a parameter of the component called;
//! - a Query's `source`: a `ui::HttpUse` of the model that is a query, each
//!   argument one of its `fields`; its scope is `ui::Loaded<A>`, `A` the
//!   use's `answer`;
//! - a Program's `run`: a `ui::ProgramRun` of the model; its scope is
//!   `ui::RunState` (records/run-host-design.md §2);
//! - an event's action: a `ui::Action` of the model, each named argument a
//!   parameter of it and every parameter given; a form scope (`as`) is
//!   `ui::FormScope<A>`, `A` the `answer` of the action's transport; a call
//!   that binds a scope and onSubmit (records/console-design.md D142) calls
//!   a component of the model whose body is a form, and its content and its
//!   action see the scope;
//! - the name of a source or an action as spec resolves it in a unit of the
//!   request (D73): a bare name in the units' package, else in the root
//!   package; a qualified name as written;
//! - every field path, in a test, which is a `Bool`, an Each's `of`, which
//!   is a list or a set whose item the Each binds, an operand of `==` and
//!   `!=`, a key, a text run, an attribute's value and an action's
//!   argument: its root a name in scope, each further segment a field of
//!   the type reached, through `Option` and the values of a `Map`;
//! - `count(path)` (records/console-design.md D140): its path a list, a set
//!   or a map, its value a `Natural`;
//! - an ordering, `<`, `<=`, `>` or `>=` (D141): its operands are values,
//!   never members, of one kind of natural, decimal or duration; a decimal
//!   literal is a `Decimal` and a duration literal a `Duration` (D148), so
//!   a comparison of one with a value of another kind is refused by name;
//! - a value given for a parameter, an attribute of a call or an argument
//!   of an action, is of the kind of the parameter's type;
//! - a bare name compared with a field (D21, D45): a member of the closed
//!   set or inline enum of the other side's type; two sides of known types
//!   are of one kind, since values of different kinds are unequal.
//!
//! A `Value` (S-2: `ValueEntry.value`, the values of `FormScope.draft`) is a
//! value of any kind, and it fits wherever a value does. A path reads two
//! parts of it, as its model JSON holds them (spec docs/contracts.md §1;
//! records/console-design.md D117): `kind`, a `Text` that names its kind
//! (`bool`, `nat`, `duration`, `text`, `member`, `ref`, `list`), and
//! `items`, a `List<Value>` of the items of a list, absent for every other
//! kind.

use std::collections::BTreeMap;

use jsx_syntax::{
    Attribute, Call, Component, Each, Element, Expr, If, Node, Program, Query, Span, Value,
};
use spec_model::{BUILTIN_TYPES, Instance, Model, TypeRef, Value as SpecValue};

/// What does not resolve: the coverage kind of its construct, why, and its
/// place in the input.
pub(crate) struct Problem {
    pub kind: &'static str,
    pub reason: String,
    pub span: Span,
}

/// The components a template may call, by tag, with the parameters each
/// declares: the inputs of the request (`instance`, each parameter's name
/// and type as written).
pub(crate) type Inputs = BTreeMap<String, (String, Vec<(String, String)>)>;

/// A type the resolver knows, or none: the slot, a `Value`, a type argument
/// it does not know.
type Ty = Option<TypeRef>;

pub(crate) struct Resolver<'a> {
    model: &'a Model,
    inputs: &'a Inputs,
    /// The package the units declare (D73), where a bare name of an action
    /// or a use resolves first.
    package: &'a str,
    /// The names in scope, innermost last (D45).
    scope: Vec<(String, Ty)>,
    problems: Vec<Problem>,
    /// The component instance each tag names, of those resolved.
    pub calls: BTreeMap<String, String>,
}

impl<'a> Resolver<'a> {
    pub(crate) fn new(model: &'a Model, inputs: &'a Inputs, package: &'a str) -> Resolver<'a> {
        Resolver {
            model,
            inputs,
            package,
            scope: Vec::new(),
            problems: Vec::new(),
            calls: BTreeMap::new(),
        }
    }

    /// The problems of `c`.
    pub(crate) fn component(mut self, c: &Component) -> (Vec<Problem>, BTreeMap<String, String>) {
        for p in c.parameters() {
            let ty = match parse_type(&p.value_type) {
                Some(t) => match self.known(&t) {
                    Ok(()) => Some(t),
                    Err(why) => {
                        self.problem(
                            "parameter",
                            format!("the type `{}` of `{}`: {why}", p.value_type, p.name),
                            p.type_span,
                        );
                        None
                    }
                },
                None => {
                    self.problem(
                        "parameter",
                        format!(
                            "the type `{}` of `{}` is no type: a name, with type arguments in \
                             `<>`",
                            p.value_type, p.name
                        ),
                        p.type_span,
                    );
                    None
                }
            };
            self.scope.push((p.name.clone(), ty));
        }
        if let Some(s) = c.slot() {
            self.scope.push((s.name.clone(), None));
        }
        self.node(&c.root);
        (self.problems, self.calls)
    }

    fn problem(&mut self, kind: &'static str, reason: String, span: Span) {
        self.problems.push(Problem { kind, reason, span });
    }

    fn scoped(&mut self, name: Option<(String, Ty)>, f: impl FnOnce(&mut Self)) {
        let pushed = name.is_some();
        self.scope.extend(name);
        f(self);
        if pushed {
            self.scope.pop();
        }
    }

    fn in_scope(&self, name: &str) -> Option<&Ty> {
        self.scope
            .iter()
            .rev()
            .find(|(n, _)| n == name)
            .map(|(_, t)| t)
    }

    fn node(&mut self, n: &Node) {
        match n {
            Node::Element(e) => self.element(e),
            Node::Call(c) => self.call(c),
            Node::If(i) => self.choose(i),
            Node::Each(e) => self.repeat(e),
            Node::Query(q) => self.query(q),
            Node::Program(p) => self.program(p),
            Node::Insertion(_) => {}
        }
    }

    /// The expression of an attribute's value, typed: its paths resolve,
    /// its comparisons hold (D45).
    fn attribute(&mut self, a: &Attribute) -> Option<Ty> {
        match &a.value {
            Value::Expr { expr, .. } => self.type_of(expr),
            Value::Text { .. } => Some(Some(TypeRef::named("Text"))),
            Value::Action { .. } => Some(None),
            Value::Message { call, .. } => {
                self.message(call);
                Some(Some(TypeRef::named("Text")))
            }
        }
    }

    /// A message filled when the page is built (records/console-design.md
    /// D83): its name is a Text in scope, which holds its text, and each
    /// argument's paths resolve.
    fn message(&mut self, call: &jsx_syntax::ActionCall) {
        match self.in_scope(&call.action).cloned() {
            None => self.problem(
                "attribute:message",
                format!(
                    "no Text `{}` in scope holds the message; a message is a Text parameter",
                    call.action
                ),
                call.action_span,
            ),
            Some(Some(t)) if class(self.model, &t).as_deref() != Some("Text") => self.problem(
                "attribute:message",
                format!(
                    "`{}` is a {}; a message is held by a Text",
                    call.action,
                    type_text(&t)
                ),
                call.action_span,
            ),
            Some(_) => {}
        }
        for arg in &call.arguments {
            self.type_of(&arg.value);
        }
    }

    /// The paths and comparisons of a text body.
    fn runs(&mut self, t: &jsx_syntax::TextBody) {
        for run in &t.runs {
            if let jsx_syntax::TextRun::Expr { expr, .. } = run {
                self.type_of(expr);
            }
        }
    }

    /// A value given for a parameter: of the parameter's kind where both
    /// types are known, since values of different kinds are unequal.
    fn fits(
        &mut self,
        given: Option<Ty>,
        parameter: &str,
        ty: &Option<TypeRef>,
        of: &str,
        span: Span,
    ) {
        let (Some(Some(given)), Some(ty)) = (given, ty) else {
            return;
        };
        let (Some(a), Some(b)) = (class(self.model, &given), class(self.model, ty)) else {
            return;
        };
        if a != b {
            self.problem(
                "argument",
                format!(
                    "a {} for the parameter `{parameter}` of {of}, a {}",
                    type_text(&given),
                    type_text(ty)
                ),
                span,
            );
        }
    }

    fn element(&mut self, e: &Element) {
        let action = e.attributes.iter().find_map(|a| match &a.value {
            Value::Action { call, .. } => Some(call),
            _ => None,
        });
        let scope = match e.attribute("as").map(|a| &a.value) {
            Some(Value::Text { text, .. }) => {
                let answer = action.and_then(|call| self.action_answer(&call.action));
                Some((
                    text.clone(),
                    answer.map(|a| generic("ui::FormScope", vec![a])),
                ))
            }
            _ => None,
        };
        self.scoped(scope, |r| {
            for a in &e.attributes {
                match &a.value {
                    Value::Action { call, .. } => r.action(call),
                    _ => {
                        r.attribute(a);
                    }
                }
            }
            if let Some(k) = &e.key {
                r.type_of(&k.expr);
            }
            if let Some(t) = &e.text {
                r.runs(t);
            }
            for child in &e.children {
                r.node(child);
            }
        });
    }

    /// The `answer` of the transport of the action `name`, if the model
    /// has both and the answer is a type of it.
    fn action_answer(&self, name: &str) -> Option<TypeRef> {
        let action = self.named(name, "ui::Action")?;
        let transport = reference(action, "transport")?;
        let http_use = self.instance_of(transport, "ui::HttpUse")?;
        let answer = parse_type(text(http_use, "answer")?)?;
        self.known(&answer).ok().map(|()| answer)
    }

    fn action(&mut self, call: &jsx_syntax::ActionCall) {
        let Some(action) = self.named(&call.action, "ui::Action") else {
            self.problem(
                "action",
                format!("the model has no ui::Action `{}`", call.action),
                call.action_span,
            );
            return;
        };
        let parameters = self.parameters(action, "parameters");
        let of = format!("the action `{}`", call.action);
        for arg in &call.arguments {
            let given = self.type_of(&arg.value);
            match parameters.iter().find(|(n, _)| n == &arg.name) {
                Some((_, ty)) => self.fits(given, &arg.name, ty, &of, arg.span),
                None => self.problem(
                    "argument",
                    format!(
                        "the action `{}` has no parameter `{}`; it takes {}",
                        call.action,
                        arg.name,
                        param_names(&parameters)
                    ),
                    arg.name_span,
                ),
            }
        }
        for (p, _) in &parameters {
            if !call.arguments.iter().any(|a| &a.name == p) {
                self.problem(
                    "argument",
                    format!(
                        "no argument for the parameter `{p}` of the action `{}`",
                        call.action
                    ),
                    call.span,
                );
            }
        }
    }

    /// The `ui::Parameter`s the field `field` of `owner` lists: each name
    /// and its type, when `valueType` names one of the model.
    fn parameters(&self, owner: &Instance, field: &str) -> Vec<(String, Option<TypeRef>)> {
        references(owner, field)
            .into_iter()
            .filter_map(|r| self.instance_of(r, "ui::Parameter"))
            .filter_map(|p| {
                let name = text(p, "name")?.to_string();
                let ty = text(p, "valueType")
                    .and_then(parse_type)
                    .filter(|t| self.known(t).is_ok());
                Some((name, ty))
            })
            .collect()
    }

    fn call(&mut self, c: &Call) {
        let tag = c.tag.name.as_str();
        let callee = if let Some((instance, params)) = self.inputs.get(tag) {
            let params = params
                .iter()
                .map(|(n, t)| (n.clone(), parse_type(t).filter(|t| self.known(t).is_ok())))
                .collect();
            Some((instance.clone(), params))
        } else {
            self.model
                .instances
                .iter()
                .find(|i| i.ty == "ui::Component" && text(i, "symbol") == Some(tag))
                .map(|i| (i.name.clone(), self.parameters(i, "parameters")))
        };
        let of = format!("<{tag}>");
        let params: Vec<(String, Option<TypeRef>)> = match callee {
            Some((instance, params)) => {
                self.calls.insert(tag.to_string(), instance);
                params
            }
            None => {
                self.problem(
                    "call",
                    format!("no component of that name: <{tag}>"),
                    c.tag.span,
                );
                Vec::new()
            }
        };
        let known = !params.is_empty() || self.calls.contains_key(tag);
        // The form scope and the submission a call of a form binds (D142)
        // are no arguments.
        let submit = c.attributes.iter().find_map(|a| match &a.value {
            Value::Action { call, .. } => Some((a, call)),
            _ => None,
        });
        for a in &c.attributes {
            if a.name == "as" || matches!(a.value, Value::Action { .. }) {
                continue;
            }
            let given = self.attribute(a);
            match params.iter().find(|(n, _)| n == &a.name) {
                Some((_, ty)) => self.fits(given, &a.name, ty, &of, a.span),
                None if known => self.problem(
                    "argument",
                    format!(
                        "<{tag}> declares no parameter `{}`; it takes {}",
                        a.name,
                        param_names(&params)
                    ),
                    a.span,
                ),
                None => {}
            }
        }
        if let Some(k) = &c.key {
            self.type_of(&k.expr);
        }
        let scope = match (c.attributes.iter().find(|a| a.name == "as"), submit) {
            (
                Some(Attribute {
                    value: Value::Text { text: name, .. },
                    ..
                }),
                Some((a, call)),
            ) => {
                if let Some(instance) = self.calls.get(tag).cloned()
                    && !self.inputs.contains_key(tag)
                    && !self.is_form(&instance)
                {
                    self.problem(
                        "call",
                        format!(
                            "<{tag}> binds onSubmit and its scope on the root of its body, which \
                             is no Form"
                        ),
                        a.span,
                    );
                }
                let answer = self.action_answer(&call.action);
                Some((
                    name.clone(),
                    answer.map(|a| generic("ui::FormScope", vec![a])),
                ))
            }
            _ => None,
        };
        // A call binds onPress on the button its component's body is
        // (records/run-host-design.md §3.1).
        if let Some((a, _)) = submit.filter(|(a, _)| a.name == "onPress")
            && let Some(instance) = self.calls.get(tag).cloned()
            && !self.inputs.contains_key(tag)
            && !self.is_button(&instance)
        {
            self.problem(
                "call",
                format!("<{tag}> binds onPress on the root of its body, which is no button"),
                a.span,
            );
        }
        self.scoped(scope, |r| {
            if let Some((_, call)) = submit {
                r.action(call);
            }
            match &c.body {
                jsx_syntax::CallBody::None => {}
                jsx_syntax::CallBody::Text(t) => r.runs(t),
                jsx_syntax::CallBody::Children { nodes, .. } => {
                    for n in nodes {
                        r.node(n);
                    }
                }
            }
        });
    }

    /// Whether the body of the component `instance` is one element, a form
    /// (records/console-design.md D142).
    fn is_form(&self, instance: &str) -> bool {
        let at = |name: &str, ty: &str| self.instance_of(name, ty);
        let control = at(instance, "ui::Component")
            .and_then(|c| at(reference(c, "body")?, "ui::Body"))
            .and_then(|b| at(reference(b, "element")?, "ui::Element"))
            .and_then(|e| at(reference(e, "semantics")?, "ui::Semantics"))
            .and_then(|s| value(s, "control"));
        matches!(control, Some(SpecValue::Member { name }) if name == "Form")
    }

    /// Whether the body of the component `instance` is one element, a button
    /// (an ActionButton, records/run-host-design.md §3.1).
    fn is_button(&self, instance: &str) -> bool {
        let at = |name: &str, ty: &str| self.instance_of(name, ty);
        let control = at(instance, "ui::Component")
            .and_then(|c| at(reference(c, "body")?, "ui::Body"))
            .and_then(|b| at(reference(b, "element")?, "ui::Element"))
            .and_then(|e| at(reference(e, "semantics")?, "ui::Semantics"))
            .and_then(|s| value(s, "control"));
        matches!(control, Some(SpecValue::Member { name }) if name == "ActionButton")
    }

    fn choose(&mut self, i: &If) {
        if let Value::Expr { expr, .. } = &i.test.value
            && let Some(Some(t)) = self.type_of(expr)
            && class(self.model, &t).as_deref() != Some("Bool")
        {
            self.problem(
                "test",
                format!(
                    "`{}` is a {}; a test is a Bool",
                    source(expr),
                    type_text(&t)
                ),
                expr.span(),
            );
        }
        self.node(&i.then);
        if let Some(e) = &i.otherwise {
            self.node(&e.body);
        }
    }

    fn repeat(&mut self, e: &Each) {
        let item = match &e.item.value {
            Value::Text { text, .. } => text.clone(),
            _ => String::new(),
        };
        let mut item_ty = None;
        if let Value::Expr { expr, .. } = &e.of.value
            && let Some(Some(t)) = self.type_of(expr)
        {
            match unwrap_option(&t) {
                TypeRef::Named { name, args } if (name == "List" || name == "Set") => {
                    item_ty = args.first().cloned();
                }
                other => self.problem(
                    "of",
                    format!(
                        "`{}` is a {}; an Each repeats a list or a set",
                        source(expr),
                        type_text(other)
                    ),
                    expr.span(),
                ),
            }
        }
        self.scoped(Some((item, item_ty)), |r| r.node(&e.body));
    }

    fn query(&mut self, q: &Query) {
        let source_name = match &q.source.value {
            Value::Text { text, .. } => text.clone(),
            _ => String::new(),
        };
        let mut scope_ty = None;
        match self.named(&source_name, "ui::HttpUse") {
            None => self.problem(
                "source",
                format!("the model has no ui::HttpUse `{source_name}`"),
                q.source.span,
            ),
            Some(u) => {
                if !matches!(value(u, "query"), Some(SpecValue::Bool { value: true })) {
                    self.problem(
                        "source",
                        format!("the use `{source_name}` is no query"),
                        q.source.span,
                    );
                }
                let fields = texts(u, "fields");
                for a in &q.arguments {
                    if !fields.contains(&a.name) {
                        self.problem(
                            "argument",
                            format!(
                                "the use `{source_name}` has no field `{}`; its fields are {}",
                                a.name,
                                names(&fields)
                            ),
                            a.span,
                        );
                    }
                }
                match text(u, "answer").and_then(parse_type) {
                    Some(answer) => match self.known(&answer) {
                        Ok(()) => scope_ty = Some(generic("ui::Loaded", vec![answer])),
                        Err(why) => self.problem(
                            "source",
                            format!("the answer of the use `{source_name}`: {why}"),
                            q.source.span,
                        ),
                    },
                    None => self.problem(
                        "source",
                        format!("the use `{source_name}` names no answer type"),
                        q.source.span,
                    ),
                }
            }
        }
        for a in &q.arguments {
            self.attribute(a);
        }
        for a in &q.messages {
            self.attribute(a);
        }
        let item = match &q.item.value {
            Value::Text { text, .. } => text.clone(),
            _ => String::new(),
        };
        self.scoped(Some((item, scope_ty)), |r| r.node(&q.body));
    }

    /// A Program's `run` names a `ui::ProgramRun` of the model; its scope is
    /// a `ui::RunState` (records/run-host-design.md §2).
    fn program(&mut self, p: &Program) {
        let run_name = match &p.run.value {
            Value::Text { text, .. } => text.clone(),
            _ => String::new(),
        };
        if self.named(&run_name, "ui::ProgramRun").is_none() {
            self.problem(
                "run",
                format!("the model has no ui::ProgramRun `{run_name}`"),
                p.run.span,
            );
        }
        for a in &p.messages {
            self.attribute(a);
        }
        let item = match &p.item.value {
            Value::Text { text, .. } => text.clone(),
            _ => String::new(),
        };
        let scope_ty = Some(TypeRef::named("ui::RunState"));
        self.scoped(Some((item, scope_ty)), |r| r.node(&p.body));
    }

    /// The instance `name` of type `ty`, `name` qualified as the model's
    /// references give it.
    fn instance_of(&self, name: &str, ty: &str) -> Option<&'a Instance> {
        self.model
            .instances
            .iter()
            .find(|i| i.name == name && i.ty == ty)
    }

    /// The instance of type `ty` a name written in a unit names, as spec
    /// resolves it there (D73): a qualified name as written, a bare one in
    /// the units' package, else in the root package.
    fn named(&self, name: &str, ty: &str) -> Option<&'a Instance> {
        if name.contains("::") || self.package.is_empty() {
            return self.instance_of(name, ty);
        }
        self.instance_of(&format!("{}::{name}", self.package), ty)
            .or_else(|| self.instance_of(name, ty))
    }

    /// The type of `e`: `None` after a problem, `Some(None)` for a type the
    /// resolver does not know.
    fn type_of(&mut self, e: &Expr) -> Option<Ty> {
        match e {
            Expr::Path { segments, span } => self.path(segments, *span),
            Expr::Text { .. } => Some(Some(TypeRef::named("Text"))),
            Expr::Bool { .. } => Some(Some(TypeRef::named("Bool"))),
            Expr::Nat { .. } => Some(Some(TypeRef::named("Natural"))),
            Expr::Decimal { .. } => Some(Some(TypeRef::named("Decimal"))),
            Expr::Duration { .. } => Some(Some(TypeRef::named("Duration"))),
            Expr::Count { of, .. } => {
                if let Some(Some(t)) = self.type_of(of)
                    && !matches!(
                        unwrap_option(&t),
                        TypeRef::Named { name, .. } if matches!(name.as_str(), "List" | "Set" | "Map" | "Value")
                    )
                {
                    self.problem(
                        "count",
                        format!(
                            "`{}` is a {}; count counts the items of a list or a set, or the \
                             entries of a map",
                            source(of),
                            type_text(&t)
                        ),
                        of.span(),
                    );
                    return None;
                }
                Some(Some(TypeRef::named("Natural")))
            }
            Expr::Compare {
                op, left, right, ..
            } => {
                if op.orders() {
                    self.order(op.symbol(), left, right);
                } else {
                    self.compare(left, right);
                }
                Some(Some(TypeRef::named("Bool")))
            }
        }
    }

    fn path(&mut self, segments: &[String], span: Span) -> Option<Ty> {
        let Some(root) = self.in_scope(&segments[0]).cloned() else {
            self.problem(
                "path",
                format!("`{}` names nothing in scope", segments.join(".")),
                span,
            );
            return None;
        };
        let mut ty = root;
        for (i, segment) in segments.iter().enumerate().skip(1) {
            let Some(t) = ty else {
                return Some(None);
            };
            match self.field(&t, segment) {
                Ok(next) => ty = next,
                Err(why) => {
                    self.problem(
                        "path",
                        format!("`{}`: {why}", segments[..=i].join(".")),
                        span,
                    );
                    return None;
                }
            }
        }
        Some(ty)
    }

    /// The type of the field `name` of a value of `ty`.
    fn field(&self, ty: &TypeRef, name: &str) -> Result<Ty, String> {
        let ty = unwrap_option(ty);
        let TypeRef::Named { name: t, args } = ty else {
            return Err(format!(
                "a value of {} has no field `{name}`",
                type_text(ty)
            ));
        };
        match t.as_str() {
            "Map" => Ok(args.get(1).cloned()),
            "Value" => match name {
                "kind" => Ok(Some(TypeRef::named("Text"))),
                "items" => Ok(Some(generic("List", vec![TypeRef::named("Value")]))),
                _ => Err(format!(
                    "a Value has no field `{name}`; a path reads its `kind` and its `items`"
                )),
            },
            builtin if BUILTIN_TYPES.contains(&builtin) => {
                Err(format!("a {} has no field `{name}`", type_text(ty)))
            }
            _ => {
                let Some(decl) = self.model.type_decl(t) else {
                    return Err(format!("the model has no type `{t}`"));
                };
                if decl.is_closed_set() {
                    return Err(format!("the closed set `{t}` has no field `{name}`"));
                }
                match decl.field(name) {
                    Some(f) if f.ty.signature().is_some() => {
                        Err(format!("`{name}` of `{t}` is an event, no value"))
                    }
                    Some(f) => Ok(substitute(&f.ty, &decl.params, args)),
                    None => Err(format!("`{t}` has no field `{name}`")),
                }
            }
        }
    }

    /// Why `ty` is no type of the model, if it is not.
    fn known(&self, ty: &TypeRef) -> Result<(), String> {
        match ty {
            TypeRef::Named { name, args } => {
                let arity = match name.as_str() {
                    "List" | "Set" | "Option" => Some(1),
                    "Map" => Some(2),
                    b if BUILTIN_TYPES.contains(&b) => Some(0),
                    _ => self.model.type_decl(name).map(|d| d.params.len()),
                };
                match arity {
                    None => Err(format!("the model has no type `{name}`")),
                    Some(n) if n != args.len() => Err(format!(
                        "`{name}` takes {n} type arguments, not {}",
                        args.len()
                    )),
                    Some(_) => args.iter().try_for_each(|a| self.known(a)),
                }
            }
            TypeRef::Enum { .. } => Ok(()),
            TypeRef::Signature { .. } => Err("an event is no value".into()),
        }
    }

    /// A comparison (D21, D45): a bare name in no scope is a member of the
    /// closed set or inline enum of the other side's type; two sides of
    /// known types are of one kind.
    fn compare(&mut self, left: &Expr, right: &Expr) {
        let member = |r: &Self, e: &Expr| match e {
            Expr::Path { segments, span }
                if segments.len() == 1 && r.in_scope(&segments[0]).is_none() =>
            {
                Some((segments[0].clone(), *span))
            }
            _ => None,
        };
        match (member(self, left), member(self, right)) {
            (Some((a, span)), Some((b, _))) => self.problem(
                "member",
                format!("`{a}` and `{b}` name nothing in scope: a comparison of two members"),
                span,
            ),
            (Some((m, span)), None) => self.member(&m, span, right),
            (None, Some((m, span))) => self.member(&m, span, left),
            (None, None) => {
                let (Some(l), Some(r)) = (self.type_of(left), self.type_of(right)) else {
                    return;
                };
                let (Some(l), Some(r)) = (l, r) else {
                    return;
                };
                let (Some(cl), Some(cr)) = (class(self.model, &l), class(self.model, &r)) else {
                    return;
                };
                if cl != cr {
                    self.problem(
                        "comparison",
                        format!(
                            "`{}` is a {} and `{}` a {}: values of different kinds are unequal",
                            source(left),
                            type_text(&l),
                            source(right),
                            type_text(&r)
                        ),
                        left.span().to(right.span()),
                    );
                }
            }
        }
    }

    /// An ordering (records/console-design.md D141): both sides are values,
    /// their paths resolve, and two sides of known types are two naturals,
    /// two decimals or two durations (spec contracts §3, which reads any
    /// other pair as unknown and its checker refuses it).
    fn order(&mut self, op: &str, left: &Expr, right: &Expr) {
        let (Some(l), Some(r)) = (self.type_of(left), self.type_of(right)) else {
            return;
        };
        let (Some(l), Some(r)) = (l, r) else {
            return;
        };
        let (Some(cl), Some(cr)) = (class(self.model, &l), class(self.model, &r)) else {
            return;
        };
        let ordered = |c: &str| matches!(c, "Natural" | "Decimal" | "Duration");
        if cl != cr || !ordered(&cl) {
            self.problem(
                "comparison",
                format!(
                    "`{}` is a {} and `{}` a {}: `{op}` orders two naturals, two decimals or two \
                     durations",
                    source(left),
                    type_text(&l),
                    source(right),
                    type_text(&r)
                ),
                left.span().to(right.span()),
            );
        }
    }

    /// The member `m` against the type of `other`.
    fn member(&mut self, m: &str, span: Span, other: &Expr) {
        let Some(Some(t)) = self.type_of(other) else {
            return;
        };
        match members(self.model, &t) {
            Members::Unknown => {}
            Members::Of(set) if set.iter().any(|s| s == m) => {}
            Members::Of(set) => self.problem(
                "member",
                format!(
                    "`{m}` is no member of {}, the type of `{}`: {}",
                    type_text(unwrap_option(&t)),
                    source(other),
                    set.join(", ")
                ),
                span,
            ),
            Members::None => self.problem(
                "member",
                format!(
                    "`{m}` names nothing in scope, and `{}`, a {}, has no members",
                    source(other),
                    type_text(&t)
                ),
                span,
            ),
        }
    }
}

trait SpanTo {
    fn to(self, end: Span) -> Span;
}

impl SpanTo for Span {
    fn to(self, end: Span) -> Span {
        Span {
            start: self.start,
            end: end.end,
        }
    }
}

enum Members {
    /// A type whose values the resolver does not know: a `Value`.
    Unknown,
    /// A closed set or an inline enum.
    Of(Vec<String>),
    /// A type without members.
    None,
}

fn members(model: &Model, ty: &TypeRef) -> Members {
    match unwrap_option(ty) {
        TypeRef::Enum { members } => Members::Of(members.clone()),
        TypeRef::Named { name, .. } if name == "Value" => Members::Unknown,
        TypeRef::Named { name, .. } => match model.type_decl(name) {
            Some(d) if d.is_closed_set() => Members::Of(d.closed.clone()),
            _ => Members::None,
        },
        TypeRef::Signature { .. } => Members::None,
    }
}

/// The kind of a value of `ty` as comparisons tell them apart (contracts
/// §3: values of different kinds are unequal); none for a `Value`.
fn class(model: &Model, ty: &TypeRef) -> Option<String> {
    match unwrap_option(ty) {
        TypeRef::Named { name, .. } => match name.as_str() {
            "Value" => None,
            "Text" | "Path" | "Digest" => Some("Text".into()),
            "Bool" | "Natural" | "Decimal" | "Duration" | "List" | "Set" | "Map" => {
                Some(name.clone())
            }
            _ => match model.type_decl(name) {
                Some(d) if d.is_closed_set() => Some(format!("member of {name}")),
                _ => Some(name.clone()),
            },
        },
        TypeRef::Enum { members } => Some(format!("member of {}", members.join(" | "))),
        TypeRef::Signature { .. } => Some("event".into()),
    }
}

fn unwrap_option(ty: &TypeRef) -> &TypeRef {
    match ty {
        TypeRef::Named { name, args } if name == "Option" && args.len() == 1 => {
            unwrap_option(&args[0])
        }
        other => other,
    }
}

fn generic(name: &str, args: Vec<TypeRef>) -> TypeRef {
    TypeRef::Named {
        name: name.into(),
        args,
    }
}

/// `ty` with each type parameter of `params` replaced by its argument.
fn substitute(ty: &TypeRef, params: &[String], args: &[TypeRef]) -> Ty {
    match ty {
        TypeRef::Named { name, args: inner } if inner.is_empty() => {
            match params.iter().position(|p| p == name) {
                Some(i) => args.get(i).cloned(),
                None => Some(ty.clone()),
            }
        }
        TypeRef::Named { name, args: inner } => Some(TypeRef::Named {
            name: name.clone(),
            args: inner
                .iter()
                .map(|a| substitute(a, params, args))
                .collect::<Option<Vec<_>>>()?,
        }),
        other => Some(other.clone()),
    }
}

/// A type as a parameter's `valueType` or a use's `answer` writes it:
/// `ui::ServiceType`, `List<ui::ServiceInstance>`,
/// `ui::FormScope<ui::TraceLine>`, `Low | High`.
pub(crate) fn parse_type(text: &str) -> Option<TypeRef> {
    let text = text.trim();
    if text.contains('|') && !text.contains('<') {
        let members: Vec<String> = text.split('|').map(|m| m.trim().to_string()).collect();
        return members
            .iter()
            .all(|m| identifier(m))
            .then_some(TypeRef::Enum { members });
    }
    let (ty, rest) = named(text)?;
    rest.trim().is_empty().then_some(ty)
}

fn named(text: &str) -> Option<(TypeRef, &str)> {
    let text = text.trim_start();
    let end = text
        .find(|c: char| !(c.is_ascii_alphanumeric() || c == '_' || c == ':'))
        .unwrap_or(text.len());
    let name = &text[..end];
    if name.is_empty() || !name.split("::").all(identifier) {
        return None;
    }
    let mut rest = text[end..].trim_start();
    let mut args = Vec::new();
    if let Some(inner) = rest.strip_prefix('<') {
        rest = inner;
        loop {
            let (arg, after) = named(rest)?;
            args.push(arg);
            let after = after.trim_start();
            if let Some(a) = after.strip_prefix(',') {
                rest = a;
            } else {
                rest = after.strip_prefix('>')?;
                break;
            }
        }
    }
    Some((
        TypeRef::Named {
            name: name.to_string(),
            args,
        },
        rest,
    ))
}

fn identifier(s: &str) -> bool {
    let mut chars = s.chars();
    chars
        .next()
        .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
        && chars.all(|c| c.is_ascii_alphanumeric() || c == '_')
}

/// The canonical text of a type: `List<Text>`, `Low | High`.
fn type_text(ty: &TypeRef) -> String {
    match ty {
        TypeRef::Named { name, args } if args.is_empty() => name.clone(),
        TypeRef::Named { name, args } => format!(
            "{name}<{}>",
            args.iter().map(type_text).collect::<Vec<_>>().join(", ")
        ),
        TypeRef::Enum { members } => members.join(" | "),
        TypeRef::Signature { .. } => "an event".into(),
    }
}

/// The source text of a path or a literal, as the template writes it.
fn source(e: &Expr) -> String {
    match e {
        Expr::Path { segments, .. } => segments.join("."),
        Expr::Text { value, .. } => format!("{value:?}"),
        Expr::Bool { value, .. } => value.to_string(),
        Expr::Nat { value, .. } => value.to_string(),
        Expr::Decimal { numeral, .. } => numeral.clone(),
        Expr::Duration { text, .. } => text.clone(),
        Expr::Count { of, .. } => format!("count({})", source(of)),
        Expr::Compare {
            op, left, right, ..
        } => format!("{} {} {}", source(left), op.symbol(), source(right)),
    }
}

fn param_names(params: &[(String, Option<TypeRef>)]) -> String {
    names(&params.iter().map(|(n, _)| n.clone()).collect::<Vec<_>>())
}

fn names(items: &[String]) -> String {
    if items.is_empty() {
        "none".into()
    } else {
        items
            .iter()
            .map(|i| format!("`{i}`"))
            .collect::<Vec<_>>()
            .join(", ")
    }
}

fn value<'i>(i: &'i Instance, field: &str) -> Option<&'i SpecValue> {
    i.values.iter().find(|a| a.field == field).map(|a| &a.value)
}

fn text<'i>(i: &'i Instance, field: &str) -> Option<&'i str> {
    match value(i, field)? {
        SpecValue::Text { value } => Some(value),
        _ => None,
    }
}

fn texts(i: &Instance, field: &str) -> Vec<String> {
    match value(i, field) {
        Some(SpecValue::List { items }) => items
            .iter()
            .filter_map(|v| match v {
                SpecValue::Text { value } => Some(value.clone()),
                _ => None,
            })
            .collect(),
        _ => Vec::new(),
    }
}

fn reference<'i>(i: &'i Instance, field: &str) -> Option<&'i str> {
    match value(i, field)? {
        SpecValue::Ref { name } => Some(name),
        _ => None,
    }
}

fn references<'i>(i: &'i Instance, field: &str) -> Vec<&'i str> {
    match value(i, field) {
        Some(SpecValue::List { items }) => items
            .iter()
            .filter_map(|v| match v {
                SpecValue::Ref { name } => Some(name.as_str()),
                _ => None,
            })
            .collect(),
        _ => Vec::new(),
    }
}

/// The first construct of `c` that needs the model, for a request that
/// carries none: a parameter's type, a call of a component no input is, a
/// test, an Each, a Query, an event, a comparison.
pub(crate) fn needs_model(c: &Component, inputs: &Inputs) -> Option<(Span, &'static str)> {
    if let Some(p) = c.parameters().first() {
        return Some((p.type_span, "a parameter's type"));
    }
    for n in c.root.preorder() {
        let found = match n {
            Node::Call(call) if !inputs.contains_key(&call.tag.name) => {
                Some((call.tag.span, "a call of a component no input is"))
            }
            Node::If(i) => Some((i.test.span, "a test")),
            Node::Each(e) => Some((e.of.span, "an Each")),
            Node::Query(q) => Some((q.source.span, "a Query")),
            Node::Program(p) => Some((p.run.span, "a Program")),
            Node::Element(e) => e.attributes.iter().find_map(|a| match &a.value {
                Value::Action { .. } => Some((a.span, "an event")),
                Value::Expr {
                    expr: Expr::Compare { .. },
                    ..
                } => Some((a.span, "a comparison")),
                _ => None,
            }),
            _ => None,
        };
        if found.is_some() {
            return found;
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    fn named_type(name: &str, args: Vec<TypeRef>) -> TypeRef {
        TypeRef::Named {
            name: name.into(),
            args,
        }
    }

    #[test]
    fn a_type_text_parses_into_its_names_and_arguments() {
        assert_eq!(parse_type("Text"), Some(TypeRef::named("Text")));
        assert_eq!(
            parse_type("List<ui::ServiceInstance>"),
            Some(named_type(
                "List",
                vec![TypeRef::named("ui::ServiceInstance")]
            ))
        );
        assert_eq!(
            parse_type("Map<Text, ui::FormScope<ui::TraceLine>>"),
            Some(named_type(
                "Map",
                vec![
                    TypeRef::named("Text"),
                    named_type("ui::FormScope", vec![TypeRef::named("ui::TraceLine")])
                ]
            ))
        );
        assert_eq!(
            parse_type("Low | High"),
            Some(TypeRef::Enum {
                members: vec!["Low".into(), "High".into()]
            })
        );
        for bad in [
            "",
            "List<",
            "List<Text",
            "a b",
            "ui::",
            "List<Text>>",
            "1x",
            "A | 2",
        ] {
            assert_eq!(parse_type(bad), None, "{bad}");
        }
    }
}
