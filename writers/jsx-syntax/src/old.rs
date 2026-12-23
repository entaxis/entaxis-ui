//! The component files of UI 0.6.x: a field block that names a package, its
//! arguments and its local values, and a template of HTML elements, calls of
//! components and expressions of the old language
//! (records/old-page-reader.md). The markup is read by [`crate::document`];
//! this module reads the field block, the texts and the expressions. What an
//! element or a call becomes is decided by the reader.
//!
//! It goes with the reader of these files, when no page of UI 0.6.x is left.

use std::mem;

use crate::document::{self, AttributeKind, Body, Item as Raw, Node, Value};
use crate::expr::close_brace;
use crate::markup::syntax;
use crate::{Class, Refusal, Span, Summary, header};

/// An expression nests at most this deep.
const DEPTH: usize = 64;

/// The binary operators from the loosest to the tightest. A comparison takes
/// two operands and no third.
const LEVELS: [&[&str]; 5] = [
    &["||"],
    &["&&"],
    &["==", "!=", "<=", ">=", "<", ">"],
    &["+", "-"],
    &["*", "/"],
];
const COMPARISON: usize = 2;

/// One component file.
#[derive(Clone, Debug, PartialEq)]
pub struct File {
    pub summary: Option<Summary>,
    pub arguments: Vec<Argument>,
    /// The local values, `let.<name>` in an expression, in their order.
    pub lets: Vec<(String, Expr)>,
    pub items: Vec<Item>,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Argument {
    pub name: String,
    /// Whether it is of the type `html`: a drawing, not a value.
    pub drawing: bool,
}

#[derive(Clone, Debug, PartialEq)]
pub enum Item {
    Text {
        text: String,
        span: Span,
    },
    /// `{expression}`.
    Value {
        value: Expr,
        span: Span,
    },
    /// An HTML element, or the call of a component by its name.
    Element(Element),
    If {
        test: Expr,
        then: Vec<Item>,
        otherwise: Vec<Item>,
        span: Span,
    },
    Each {
        of: Expr,
        item: String,
        items: Vec<Item>,
        span: Span,
    },
}

#[derive(Clone, Debug, PartialEq)]
pub struct Element {
    pub tag: String,
    pub attributes: Vec<Attribute>,
    pub items: Vec<Item>,
    pub span: Span,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Attribute {
    pub name: String,
    pub value: Expr,
    pub span: Span,
}

/// An expression of the old language.
#[derive(Clone, Debug, PartialEq)]
pub enum Expr {
    Name(String),
    Number(String),
    Text(String),
    Bool(bool),
    Null,
    Not(Box<Expr>),
    Negative(Box<Expr>),
    Binary(&'static str, Box<Expr>, Box<Expr>),
    Field(Box<Expr>, String),
    Index(Box<Expr>, Box<Expr>),
    Call(String, Vec<Expr>),
    List(Vec<Expr>),
    Map(Vec<(String, Expr)>),
    /// `a => b => e`, a function of two arguments, has two names.
    Lambda(Vec<String>, Box<Expr>),
    /// The texts and the values of a template literal, in their order.
    Template(Vec<Expr>),
}

/// Whether `src` is a component file of UI 0.6.x: its field block names the
/// package, which no component of this line does.
pub fn is_old(src: &str) -> bool {
    header::sections(src)
        .is_ok_and(|(fields, _)| fields.text(src).lines().any(|l| l.starts_with("package:")))
}

/// The component file `src`, or the first construct that is not read.
pub fn read(src: &str) -> Result<File, Refusal> {
    let document = document::component(src)?;
    let mut file = fields(src, document.fields)?;
    file.items = items(src, document.items)?;
    Ok(file)
}

fn unsupported(kind: &str, reason: impl Into<String>, span: Span) -> Refusal {
    Refusal {
        span,
        ..Refusal::new(kind, Class::Unsupported, reason, 0, 0)
    }
}

fn malformed(detail: impl Into<String>, span: Span) -> Refusal {
    syntax(span.start as usize, span.end as usize, detail)
}

fn fields(src: &str, block: Span) -> Result<File, Refusal> {
    let mut file = File {
        summary: None,
        arguments: Vec::new(),
        lets: Vec::new(),
        items: Vec::new(),
    };
    let mut section = "";
    let mut next = block.start as usize;
    for line in block.text(src).split_inclusive('\n') {
        let start = next;
        next += line.len();
        let text = line.trim_end();
        let entry = text.trim_start();
        let indent = text.len() - entry.len();
        // The examples of a component are data of the old tests.
        if entry.is_empty() || (section == "examples" && (indent > 0 || entry.starts_with('-'))) {
            continue;
        }
        let at = Span::new(start + indent, start + text.len());
        let Some((key, value)) = entry.split_once(':') else {
            return Err(malformed("a line of the field block is `key: value`", at));
        };
        let value = value.trim();
        match (indent > 0, if indent > 0 { section } else { key }) {
            (false, "package") => section = "",
            (false, "summary") => {
                section = "";
                file.summary = scalar(value).map(|text| Summary {
                    span: at,
                    text,
                    text_span: at,
                });
            }
            (false, "args" | "let" | "examples") if value.is_empty() => {
                section = key;
            }
            (true, "args") => file.arguments.push(Argument {
                name: key.to_string(),
                drawing: value == "html",
            }),
            (true, "let") => {
                let value = scalar(value).ok_or_else(|| {
                    malformed(format!("the value of `{key}` is no text of one line"), at)
                })?;
                let value = expression(&value).map_err(|why| malformed(why, at))?;
                file.lets.push((key.to_string(), value));
            }
            _ => {
                return Err(unsupported(
                    "field-block",
                    format!("`{key}` of a component of UI 0.6.x has no form in the new line"),
                    at,
                ));
            }
        }
    }
    Ok(file)
}

/// The text of a YAML scalar of one line.
fn scalar(value: &str) -> Option<String> {
    if let Some(rest) = value.strip_prefix('\'') {
        return Some(rest.strip_suffix('\'')?.replace("''", "'"));
    }
    if value.starts_with('"') {
        return literal(value);
    }
    header::plain(value).then(|| value.to_string())
}

fn items(src: &str, raw: Vec<Raw>) -> Result<Vec<Item>, Refusal> {
    let mut out = Vec::new();
    for item in raw {
        match item {
            Raw::Text { span } => {
                let text = references(&lines(span.text(src)));
                if !text.is_empty() {
                    out.push(Item::Text { text, span });
                }
            }
            Raw::Expr { span, inner } => {
                let source = inner.text(src).trim();
                if source.is_empty() || (source.starts_with("/*") && source.ends_with("*/")) {
                    continue;
                }
                if source.starts_with("...") {
                    return Err(unsupported("spread", "a spread of children", span));
                }
                out.push(match literal(source) {
                    Some(text) => Item::Text { text, span },
                    None => Item::Value {
                        value: expression(source).map_err(|why| malformed(why, span))?,
                        span,
                    },
                });
            }
            Raw::Node(node) => out.push(self::node(src, node)?),
            Raw::Comment { span } => return Err(malformed("`<` starts no tag", span)),
        }
    }
    Ok(out)
}

fn node(src: &str, node: Node) -> Result<Item, Refusal> {
    let span = node.span;
    let mut attributes = Vec::new();
    for a in node.attrs {
        match a.kind {
            AttributeKind::Named { name, value, .. } => {
                let value = attribute(src, value, a.span)?;
                attributes.push(Attribute {
                    name,
                    value,
                    span: a.span,
                });
            }
            AttributeKind::Comment => {}
            AttributeKind::Spread => {
                return Err(unsupported("spread", "a spread of attributes", a.span));
            }
        }
    }
    let raw = match node.body {
        Body::SelfClosing => Vec::new(),
        Body::Content { items, .. } => items,
    };
    let mut inner = Vec::new();
    let mut otherwise = None;
    for item in raw {
        match item {
            Raw::Node(n) if n.name == "Else" && node.name == "If" => {
                let Body::Content { items: branch, .. } = n.body else {
                    continue;
                };
                otherwise = Some(items(src, branch)?);
            }
            Raw::Text { span } if otherwise.is_some() && span.text(src).trim().is_empty() => {}
            _ if otherwise.is_some() => {
                return Err(malformed("<Else> is the last child of its <If>", span));
            }
            other => inner.push(other),
        }
    }
    let inner = items(src, inner)?;
    let mut take = |name: &str| {
        let at = attributes.iter().position(|a| a.name == name);
        at.map(|at| attributes.remove(at).value)
            .ok_or_else(|| malformed(format!("<{}> needs `{name}`", node.name), span))
    };
    let read = match node.name.as_str() {
        "If" => Item::If {
            test: source(take("test")?, span)?,
            then: inner,
            otherwise: otherwise.unwrap_or_default(),
            span,
        },
        "Each" => {
            let of = source(take("of")?, span)?;
            let Expr::Text(item) = take("as")? else {
                return Err(malformed("`as` names the item", span));
            };
            Item::Each {
                of,
                item,
                items: inner,
                span,
            }
        }
        "Else" => return Err(malformed("<Else> outside an <If>", span)),
        "Slot" => {
            return Err(unsupported(
                "slot",
                "a named slot of a component of UI 0.6.x",
                span,
            ));
        }
        _ => {
            return Ok(Item::Element(Element {
                tag: node.name,
                attributes,
                items: inner,
                span,
            }));
        }
    };
    match attributes.first() {
        Some(a) => Err(malformed(
            format!("<{}> takes no `{}`", node.name, a.name),
            a.span,
        )),
        None => Ok(read),
    }
}

/// A test and a list are kept as their source: a quoted one is an expression.
fn source(value: Expr, span: Span) -> Result<Expr, Refusal> {
    match value {
        Expr::Text(text) => expression(&text).map_err(|why| malformed(why, span)),
        other => Ok(other),
    }
}

fn attribute(src: &str, value: Value, span: Span) -> Result<Expr, Refusal> {
    match value {
        Value::None => Ok(Expr::Text("true".into())),
        Value::Str { value, .. } => Ok(Expr::Text(references(value.text(src)))),
        Value::Expr { inner } => {
            let text = inner.text(src).trim();
            if let Some(text) = literal(text) {
                return Ok(Expr::Text(text));
            }
            let read = if text.starts_with('`') {
                template(text, 0)
            } else {
                expression(text)
            };
            read.map_err(|why| malformed(why, span))
        }
        Value::Element | Value::Bare => Err(malformed(
            "an attribute's value is a quoted text or an {expression}",
            span,
        )),
    }
}

/// A text of the markup as JSX reads it: a line break and the spaces around
/// it are one space, and none at the start or the end.
fn lines(text: &str) -> String {
    let all: Vec<&str> = text.split('\n').collect();
    let space = [' ', '\t', '\r'];
    let last = all.len() - 1;
    let mut kept = Vec::new();
    for (i, line) in all.iter().copied().enumerate() {
        let line = if i > 0 {
            line.trim_start_matches(space)
        } else {
            line
        };
        let line = if i < last {
            line.trim_end_matches(space)
        } else {
            line
        };
        if last == 0 || !line.is_empty() {
            kept.push(line);
        }
    }
    kept.join(" ")
}

/// `text` with its character references replaced.
fn references(text: &str) -> String {
    let mut out = String::new();
    let mut rest = text;
    while let Some(at) = rest.find('&') {
        out.push_str(&rest[..at]);
        rest = &rest[at + 1..];
        let read = rest.split_once(';').and_then(|(name, tail)| {
            let c = match name {
                "amp" => '&',
                "lt" => '<',
                "gt" => '>',
                "quot" => '"',
                "apos" => '\'',
                "nbsp" => '\u{a0}',
                _ => {
                    let number = name.strip_prefix('#')?;
                    let code = match number.strip_prefix(['x', 'X']) {
                        Some(hex) => u32::from_str_radix(hex, 16),
                        None => number.parse(),
                    };
                    char::from_u32(code.ok()?)?
                }
            };
            Some((c, tail))
        });
        match read {
            Some((c, tail)) => {
                out.push(c);
                rest = tail;
            }
            None => out.push('&'),
        }
    }
    out + rest
}

/// The text of `src` when it is one JavaScript string literal.
fn literal(src: &str) -> Option<String> {
    let quote = src.chars().next().filter(|c| matches!(c, '"' | '\''))?;
    let (text, end) = string(src, quote, true)?;
    (end == src.len()).then_some(text)
}

/// The text of the string literal that `src` starts with and the offset
/// after it. A literal of JavaScript drops the backslash of an escape it
/// does not know, and one of the old language keeps it.
fn string(src: &str, quote: char, javascript: bool) -> Option<(String, usize)> {
    let mut out = String::new();
    let mut chars = src.char_indices().skip(1);
    while let Some((at, c)) = chars.next() {
        if c == quote {
            return Some((out, at + 1));
        }
        if c != '\\' {
            out.push(c);
            continue;
        }
        let (at, escaped) = chars.next()?;
        // The digits of a character's code and how many characters they and
        // their braces take.
        let rest = &src[at + escaped.len_utf8()..];
        let code = match escaped {
            'u' if rest.starts_with('{') => {
                rest[1..].split_once('}').map(|(d, _)| (d, d.len() + 2))
            }
            'u' if javascript => rest.get(..4).map(|d| (d, 4)),
            'x' if !javascript => rest.get(..2).map(|d| (d, 2)),
            _ => None,
        };
        if let Some((digits, taken)) = code {
            out.push(char::from_u32(u32::from_str_radix(digits, 16).ok()?)?);
            chars.nth(taken - 1);
            continue;
        }
        match escaped {
            'n' => out.push('\n'),
            't' => out.push('\t'),
            'r' => out.push('\r'),
            '0' if javascript => out.push('\0'),
            '\\' | '\'' | '"' => out.push(escaped),
            other => {
                if !javascript {
                    out.push('\\');
                }
                out.push(other);
            }
        }
    }
    None
}

/// The template literal `src`, all of it.
fn template(src: &str, depth: usize) -> Result<Expr, String> {
    const OPEN: &str = "a template literal that does not close";
    let mut pieces = Vec::new();
    let mut text = String::new();
    let mut at = 1;
    loop {
        let c = src[at..].chars().next().ok_or(OPEN)?;
        match c {
            '`' => break,
            '\\' => {
                let escaped = src[at + 1..].chars().next().ok_or(OPEN)?;
                text.push(match escaped {
                    'n' => '\n',
                    't' => '\t',
                    'r' => '\r',
                    other => other,
                });
                at += 1 + escaped.len_utf8();
            }
            '$' if src[at + 1..].starts_with('{') => {
                let end = close_brace(src, at + 1).ok_or(OPEN)?;
                if !text.is_empty() {
                    pieces.push(Expr::Text(mem::take(&mut text)));
                }
                pieces.push(nested(&src[at + 2..end - 1], depth + 1)?);
                at = end;
            }
            other => {
                text.push(other);
                at += other.len_utf8();
            }
        }
    }
    if at + 1 != src.len() {
        return Err(OPEN.into());
    }
    if pieces.is_empty() {
        return Ok(Expr::Text(text));
    }
    if !text.is_empty() {
        pieces.push(Expr::Text(text));
    }
    Ok(Expr::Template(pieces))
}

/// The expression `src`, all of it.
pub fn expression(src: &str) -> Result<Expr, String> {
    nested(src, 0)
}

fn nested(src: &str, depth: usize) -> Result<Expr, String> {
    let mut p = Parser { src, at: 0, depth };
    let read = p.level(0)?;
    p.space();
    match &src[p.at..] {
        "" => Ok(read),
        rest => Err(format!("`{}` is not read", start(rest))),
    }
}

/// The start of a text, for a message.
fn start(text: &str) -> String {
    text.chars().take(20).collect()
}

struct Parser<'s> {
    src: &'s str,
    at: usize,
    depth: usize,
}

impl Parser<'_> {
    fn space(&mut self) {
        let rest = &self.src[self.at..];
        self.at += rest.len() - rest.trim_start().len();
    }

    fn take(&mut self, token: &str) -> bool {
        self.space();
        let found = self.src[self.at..].starts_with(token);
        if found {
            self.at += token.len();
        }
        found
    }

    fn need(&mut self, token: &str) -> Result<(), String> {
        if self.take(token) {
            return Ok(());
        }
        let found = start(&self.src[self.at..]);
        Err(format!("`{token}` is expected before `{found}`"))
    }

    /// The characters from here on that `keep` takes, none taken when there
    /// is none.
    fn while_(&mut self, keep: impl Fn(char) -> bool) -> Option<String> {
        let rest = &self.src[self.at..];
        let end = rest.find(|c: char| !keep(c)).unwrap_or(rest.len());
        self.at += end;
        (end > 0).then(|| rest[..end].to_string())
    }

    fn number(&mut self) -> Option<String> {
        let mut number = self.while_(|c| c.is_ascii_digit())?;
        for sign in [".", "e-", "e+", "e", "E-", "E+", "E"] {
            let rest = self.src[self.at..].strip_prefix(sign);
            if rest.is_some_and(|r| r.starts_with(|c: char| c.is_ascii_digit())) {
                self.at += sign.len();
                number.push_str(sign);
                number.extend(self.while_(|c| c.is_ascii_digit()));
            }
        }
        Some(number)
    }

    fn name(&mut self) -> Option<String> {
        self.space();
        let first = self.src[self.at..].chars().next()?;
        if !(first.is_ascii_alphabetic() || first == '_') {
            return None;
        }
        self.while_(|c| c.is_ascii_alphanumeric() || c == '_')
    }

    fn level(&mut self, level: usize) -> Result<Expr, String> {
        let Some(&operators) = LEVELS.get(level) else {
            return self.prefix();
        };
        let mut left = self.level(level + 1)?;
        while let Some(operator) = operators.iter().find(|o| self.take(o)) {
            let right = self.level(level + 1)?;
            left = Expr::Binary(operator, Box::new(left), Box::new(right));
            if level == COMPARISON {
                break;
            }
        }
        Ok(left)
    }

    fn prefix(&mut self) -> Result<Expr, String> {
        self.depth += 1;
        if self.depth > DEPTH {
            return Err(format!("an expression nests deeper than {DEPTH} levels"));
        }
        let read = if self.take("!") {
            Expr::Not(Box::new(self.prefix()?))
        } else if self.take("-") {
            Expr::Negative(Box::new(self.prefix()?))
        } else {
            self.postfix()?
        };
        self.depth -= 1;
        Ok(read)
    }

    fn postfix(&mut self) -> Result<Expr, String> {
        let mut read = self.primary()?;
        loop {
            if self.take(".") {
                read = if let Some(name) = self.name() {
                    Expr::Field(Box::new(read), name)
                } else if let Some(digits) = self.while_(|c| c.is_ascii_digit()) {
                    Expr::Index(Box::new(read), Box::new(Expr::Number(digits)))
                } else {
                    return Err("a name or a position is expected after `.`".into());
                };
            } else if self.take("[") {
                let index = self.level(0)?;
                self.need("]")?;
                read = Expr::Index(Box::new(read), Box::new(index));
            } else {
                return Ok(read);
            }
        }
    }

    fn primary(&mut self) -> Result<Expr, String> {
        if self.take("(") {
            let read = self.level(0)?;
            self.need(")")?;
            return Ok(read);
        }
        if self.take("[") {
            return Ok(Expr::List(self.list("]", Self::level_0)?));
        }
        if self.take("{") {
            return Ok(Expr::Map(self.list("}", Self::entry)?));
        }
        if let Some(text) = self.text()? {
            return Ok(Expr::Text(text));
        }
        if let Some(number) = self.number() {
            return Ok(Expr::Number(number));
        }
        let Some(name) = self.name() else {
            let found = start(&self.src[self.at..]);
            return Err(format!("a value is expected before `{found}`"));
        };
        Ok(match name.as_str() {
            "true" => Expr::Bool(true),
            "false" => Expr::Bool(false),
            "null" => Expr::Null,
            _ if self.take("(") => Expr::Call(name, self.list(")", Self::argument)?),
            _ => Expr::Name(name),
        })
    }

    fn level_0(&mut self) -> Result<Expr, String> {
        self.level(0)
    }

    /// The string literal that stands here, if one does.
    fn text(&mut self) -> Result<Option<String>, String> {
        self.space();
        let rest = &self.src[self.at..];
        let Some(quote) = rest.chars().next().filter(|c| matches!(c, '"' | '\'')) else {
            return Ok(None);
        };
        let (text, end) = string(rest, quote, false).ok_or("a text that does not close")?;
        self.at += end;
        Ok(Some(text))
    }

    /// The parts up to `close`, between them a `,`.
    fn list<T>(
        &mut self,
        close: &str,
        part: fn(&mut Self) -> Result<T, String>,
    ) -> Result<Vec<T>, String> {
        let mut out = Vec::new();
        while !self.take(close) {
            if !out.is_empty() {
                self.need(",")?;
            }
            out.push(part(self)?);
        }
        Ok(out)
    }

    fn entry(&mut self) -> Result<(String, Expr), String> {
        let key = match self.text()? {
            Some(text) => text,
            None => self
                .name()
                .ok_or("a key of a mapping is a name or a text")?,
        };
        self.need(":")?;
        Ok((key, self.level(0)?))
    }

    /// An argument of a call: a function `x => e`, or a value.
    fn argument(&mut self) -> Result<Expr, String> {
        let mut names = Vec::new();
        loop {
            let before = self.at;
            match self.name() {
                Some(name) if self.take("=>") => names.push(name),
                _ => {
                    self.at = before;
                    break;
                }
            }
        }
        let body = self.level(0)?;
        Ok(if names.is_empty() {
            body
        } else {
            Expr::Lambda(names, Box::new(body))
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn name(n: &str) -> Expr {
        Expr::Name(n.into())
    }

    fn text(t: &str) -> Expr {
        Expr::Text(t.into())
    }

    fn component(template: &str) -> String {
        format!("---\npackage: shelf\nargs:\n  b: any\n---\n{template}")
    }

    fn template_of(src: &str) -> Vec<Item> {
        read(&component(src)).expect("a component").items
    }

    fn refused(src: &str) -> (String, Class) {
        let r = read(src).expect_err("a refusal");
        (r.reason, r.class)
    }

    #[test]
    fn operators_bind_as_the_old_language_binds_them() {
        let same = |a: &str, b: &str| assert_eq!(expression(a), expression(b), "{a}");
        same(
            "a || b && c == d + e * -f.g",
            "a || (b && (c == (d + (e * (-(f.g))))))",
        );
        same("a - b - c", "(a - b) - c");
        same("!a.b[0]", "!((a.b)[0])");
        same("a.0", "a[0]");
        assert!(expression("a == b == c").is_err());
        assert!(expression("a b").is_err());
        assert!(expression("").is_err());
        assert!(expression(&"(".repeat(300)).is_err());
    }

    #[test]
    fn a_number_has_a_fraction_and_an_exponent() {
        for number in ["7", "1.5", "1e-6", "2.5e3"] {
            assert_eq!(expression(number), Ok(Expr::Number(number.into())));
        }
    }

    #[test]
    fn a_call_takes_functions_of_one_and_of_two_arguments() {
        assert_eq!(
            expression("fold(xs, 0, a => x => a)"),
            Ok(Expr::Call(
                "fold".into(),
                vec![
                    name("xs"),
                    Expr::Number("0".into()),
                    Expr::Lambda(vec!["a".into(), "x".into()], Box::new(name("a"))),
                ]
            ))
        );
        assert!(expression("a => b").is_err());
    }

    #[test]
    fn a_text_keeps_an_escape_the_old_language_does_not_know() {
        assert_eq!(expression(r"'a\'\n\q\x41\u{e9}'"), Ok(text("a'\n\\qAé")));
        assert_eq!(literal(r"'a\'\n\q\u0041'"), Some("a'\nqA".into()));
        assert_eq!(literal("'a' + 'b'"), None);
        assert_eq!(expression("'a"), Err("a text that does not close".into()));
    }

    #[test]
    fn a_mapping_and_a_list_hold_values() {
        assert_eq!(
            expression("[{a: 1.5, 'b-c': []}, true, null]"),
            Ok(Expr::List(vec![
                Expr::Map(vec![
                    ("a".into(), Expr::Number("1.5".into())),
                    ("b-c".into(), Expr::List(vec![])),
                ]),
                Expr::Bool(true),
                Expr::Null,
            ]))
        );
    }

    #[test]
    fn a_text_over_lines_is_one_line() {
        assert_eq!(lines("\n  one\n\n  two  \n"), "one two");
        assert_eq!(lines(" a "), " a ");
        assert_eq!(lines("a \n b "), "a b ");
        assert_eq!(references("a &amp;&#x41;&#66; &no; &"), "a &AB &no; &");
    }

    #[test]
    fn a_template_literal_is_its_texts_and_values() {
        let items = template_of("<p id={`b-${b.id}\\n`} hidden />");
        let [Item::Element(e)] = items.as_slice() else {
            panic!("{items:?}");
        };
        assert_eq!(
            e.attributes[0].value,
            Expr::Template(vec![
                text("b-"),
                Expr::Field(Box::new(name("b")), "id".into()),
                text("\n"),
            ])
        );
        assert_eq!(e.attributes[1].value, text("true"));
    }

    #[test]
    fn a_choice_and_a_repetition_hold_several_items() {
        let items = template_of(
            "<Each of={b.xs} as=\"x\">\n  <i />\n  {x}\n</Each>\n<If test=\"b.ok\">\n  yes\n  \
             <Else>\n    no{' '}\n  </Else>\n</If>",
        );
        let [
            Item::Each { item, items, .. },
            Item::If {
                test,
                then,
                otherwise,
                ..
            },
        ] = items.as_slice()
        else {
            panic!("{items:?}");
        };
        assert_eq!((item.as_str(), items.len()), ("x", 2));
        assert_eq!(test, &Expr::Field(Box::new(name("b")), "ok".into()));
        assert_eq!((then.len(), otherwise.len()), (1, 2));
    }

    #[test]
    fn the_field_block_gives_the_arguments_and_the_local_values() {
        let file = read(
            "---\npackage: shelf\nsummary: 'A: b'\nargs:\n  b: any\n  children: html\nlet:\n  \
             n: 'len(b.xs) + ''a'''\nexamples:\n- args:\n  - {}\n  returns: <p />\n---\n{let.n}\n",
        )
        .expect("a component");
        let arguments: Vec<_> = file
            .arguments
            .iter()
            .map(|a| (&*a.name, a.drawing))
            .collect();
        assert_eq!(arguments, [("b", false), ("children", true)]);
        assert_eq!(
            file.lets,
            [("n".to_string(), expression("len(b.xs) + 'a'").unwrap())]
        );
        assert_eq!(file.items.len(), 1);
    }

    #[test]
    fn an_old_component_names_its_package() {
        assert!(is_old(&component("")));
        assert!(!is_old(
            "---\nsummary: package\n---\n<Text id=\"a\">a</Text>"
        ));
        assert!(!is_old("<p />"));
    }

    #[test]
    fn what_has_no_form_is_refused_by_name() {
        let (reason, class) = refused("---\npackage: a\nslots:\n  x: y\n---\n<p />");
        assert_eq!(class, Class::Unsupported);
        assert!(reason.starts_with("`slots` of a component"), "{reason}");
        for (template, why) in [
            ("<Slot name=\"a\" />", "a named slot"),
            ("<p {...b} />", "a spread of attributes"),
            ("{...b}", "a spread of children"),
        ] {
            let (reason, class) = refused(&component(template));
            assert_eq!(class, Class::Unsupported, "{template}");
            assert!(reason.starts_with(why), "{template}: {reason}");
        }
        for template in [
            "<If>a</If>",
            "<If test={b} class=\"c\">a</If>",
            "<If test={b}><Else>a</Else>b</If>",
            "<Else>a</Else>",
            "<Each of={b}>a</Each>",
            "<p id={`a} />",
            "{b.}",
        ] {
            assert_eq!(
                refused(&component(template)).1,
                Class::Invalid,
                "{template}"
            );
        }
    }
}
