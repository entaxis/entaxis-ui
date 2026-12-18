//! Expressions inside braces (records/jsx-corpus.md §1b). The slice reads a
//! field path, `==` and `!=` between a field path, a text or natural literal
//! and a bare name, the orderings `<`, `<=`, `>` and `>=` between field
//! paths, naturals and counts (records/console-design.md D141), `true` and
//! `false`, a natural number in its canonical digits as an operand or as the
//! whole value of an attribute (D51, D141), `count(path)`, the number of
//! items of a list or entries of a map (D140), and in an event attribute an
//! action call with named arguments. A comparison does not chain, as spec's
//! does not. Every other form is refused: `inexpressible` where spec
//! 0.1 has no form for it (docs/grammar.md), `unsupported` where it has one
//! that the slice does not read.

use crate::{Class, Refusal, Span};

/// An expression of the slice.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Expr {
    /// `a.b.c`, or one name: a field path, or as an operand of `==` and `!=`
    /// a bare name the writer resolves (a member such as `Failed`).
    Path { segments: Vec<String>, span: Span },
    /// A double-quoted text with the escapes `\"`, `\\` and `\n`.
    Text { value: String, span: Span },
    /// `true` or `false`.
    Bool { value: bool, span: Span },
    /// A natural number in its canonical digits (`2`, no sign, no leading
    /// zero), as the whole value of an attribute: a constant such as a
    /// heading's `level={2}`.
    Nat { value: u64, span: Span },
    /// `count(path)`: the number of items of the list or entries of the map
    /// a field path reads (spec's built-in `count`, records/console-design.md
    /// D140); `of` is the path.
    Count { of: Box<Expr>, span: Span },
    /// `left == right`, `left != right`, and since D141 `left < right`,
    /// `left <= right`, `left > right` and `left >= right`.
    Compare {
        op: CompareOp,
        left: Box<Expr>,
        right: Box<Expr>,
        span: Span,
    },
}

/// The comparison operators of the slice: `==` and `!=`, and since
/// records/console-design.md D141 the orderings `<`, `<=`, `>` and `>=`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum CompareOp {
    Eq,
    Ne,
    Lt,
    Le,
    Gt,
    Ge,
}

impl CompareOp {
    /// The operator as spec writes it.
    pub fn symbol(self) -> &'static str {
        match self {
            CompareOp::Eq => "==",
            CompareOp::Ne => "!=",
            CompareOp::Lt => "<",
            CompareOp::Le => "<=",
            CompareOp::Gt => ">",
            CompareOp::Ge => ">=",
        }
    }

    /// Whether the operator orders its operands, which are values then and
    /// never members (spec contracts §3: two naturals, two decimals or two
    /// durations).
    pub fn orders(self) -> bool {
        !matches!(self, CompareOp::Eq | CompareOp::Ne)
    }
}

impl Expr {
    /// The bytes of the expression, from its first token to its last.
    pub fn span(&self) -> Span {
        match self {
            Expr::Path { span, .. }
            | Expr::Text { span, .. }
            | Expr::Bool { span, .. }
            | Expr::Nat { span, .. }
            | Expr::Count { span, .. }
            | Expr::Compare { span, .. } => *span,
        }
    }

    /// The form's name in the coverage kinds: `path`, `operator`, `text`,
    /// `bool`, `natural`, `count`.
    pub fn form(&self) -> &'static str {
        match self {
            Expr::Path { .. } => "path",
            Expr::Compare { .. } => "operator",
            Expr::Text { .. } => "text",
            Expr::Bool { .. } => "bool",
            Expr::Nat { .. } => "natural",
            Expr::Count { .. } => "count",
        }
    }
}

/// `action(name: expr, ...)`, the value of an event attribute.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ActionCall {
    pub action: String,
    pub action_span: Span,
    pub arguments: Vec<NamedArgument>,
    /// From the action's name to the closing parenthesis.
    pub span: Span,
}

/// `name: expr` of an action call.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct NamedArgument {
    pub name: String,
    pub name_span: Span,
    pub value: Expr,
    /// From the name to the end of the value.
    pub span: Span,
}

/// Where an expression stands: some forms are refused by their position.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Place {
    /// An attribute value.
    Attribute,
    /// A child of an element: a run of a text body.
    Child,
}

#[derive(Clone, Debug, PartialEq, Eq)]
enum Tok {
    Ident(String),
    Number(String),
    /// A quoted text; `value` is `None` when it holds an escape other than
    /// `\"`, `\\` and `\n`.
    Str {
        value: Option<String>,
        single: bool,
    },
    Template,
    Punct(&'static str),
    Comment,
}

#[derive(Clone, Debug)]
struct Token {
    tok: Tok,
    start: usize,
    end: usize,
}

const PUNCTS: [&str; 34] = [
    "===", "!==", "...", "==", "!=", "<=", ">=", "&&", "||", "=>", ".", ",", ":", "(", ")", "[",
    "]", "{", "}", "!", "<", ">", "+", "-", "*", "/", "%", "?", "|", "&", "=", ";", "^", "~",
];

fn syntax(start: usize, end: usize, detail: impl Into<String>) -> Refusal {
    Refusal::new(
        "syntax",
        Class::Invalid,
        format!("the construct is malformed: {}", detail.into()),
        start,
        end,
    )
}

fn ident_start(c: char) -> bool {
    c.is_ascii_alphabetic() || c == '_' || c == '$'
}

fn ident_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_' || c == '$'
}

/// The tokens of `src[start..end]`, with absolute offsets.
fn lex(src: &str, start: usize, end: usize) -> Result<Vec<Token>, Refusal> {
    let text = &src[start..end];
    let mut out = Vec::new();
    let mut chars = text.char_indices().peekable();
    while let Some(&(i, c)) = chars.peek() {
        let at = start + i;
        if c.is_whitespace() {
            chars.next();
            continue;
        }
        let rest = &text[i..];
        if rest.starts_with("//") {
            let len = rest.find('\n').unwrap_or(rest.len());
            out.push(Token {
                tok: Tok::Comment,
                start: at,
                end: at + len,
            });
            advance(&mut chars, i + len);
            continue;
        }
        if let Some(body) = rest.strip_prefix("/*") {
            let Some(close) = body.find("*/") else {
                return Err(syntax(at, end, "a comment `/*` is not closed"));
            };
            let len = close + 4;
            out.push(Token {
                tok: Tok::Comment,
                start: at,
                end: at + len,
            });
            advance(&mut chars, i + len);
            continue;
        }
        if ident_start(c) {
            let len = rest
                .char_indices()
                .find(|&(_, c)| !ident_char(c))
                .map_or(rest.len(), |(j, _)| j);
            out.push(Token {
                tok: Tok::Ident(rest[..len].to_string()),
                start: at,
                end: at + len,
            });
            advance(&mut chars, i + len);
            continue;
        }
        if c.is_ascii_digit() {
            let len = rest
                .char_indices()
                .find(|&(_, c)| !(c.is_ascii_alphanumeric() || c == '.' || c == '_'))
                .map_or(rest.len(), |(j, _)| j);
            out.push(Token {
                tok: Tok::Number(rest[..len].to_string()),
                start: at,
                end: at + len,
            });
            advance(&mut chars, i + len);
            continue;
        }
        if c == '"' || c == '\'' {
            let (len, value) = quoted(rest, c)
                .ok_or_else(|| syntax(at, end, "a quoted text is not closed on its line"))?;
            out.push(Token {
                tok: Tok::Str {
                    value,
                    single: c == '\'',
                },
                start: at,
                end: at + len,
            });
            advance(&mut chars, i + len);
            continue;
        }
        if c == '`' {
            let len = template(rest)
                .ok_or_else(|| syntax(at, end, "a template literal is not closed"))?;
            out.push(Token {
                tok: Tok::Template,
                start: at,
                end: at + len,
            });
            advance(&mut chars, i + len);
            continue;
        }
        if let Some(p) = PUNCTS.iter().find(|p| rest.starts_with(**p)) {
            out.push(Token {
                tok: Tok::Punct(p),
                start: at,
                end: at + p.len(),
            });
            advance(&mut chars, i + p.len());
            continue;
        }
        return Err(syntax(
            at,
            at + c.len_utf8(),
            format!("the character `{c}` starts no token"),
        ));
    }
    Ok(out)
}

fn advance(chars: &mut std::iter::Peekable<std::str::CharIndices<'_>>, to: usize) {
    while chars.peek().is_some_and(|&(j, _)| j < to) {
        chars.next();
    }
}

/// The length of the quoted text at the start of `rest`, and its value when
/// it holds only the escapes spec 0.1 has.
fn quoted(rest: &str, quote: char) -> Option<(usize, Option<String>)> {
    let mut value = String::new();
    let mut plain = true;
    let mut chars = rest.char_indices().skip(1);
    while let Some((j, c)) = chars.next() {
        match c {
            '\n' => return None,
            '\\' => {
                let (_, e) = chars.next()?;
                match e {
                    '"' => value.push('"'),
                    '\\' => value.push('\\'),
                    'n' => value.push('\n'),
                    '\n' => return None,
                    _ => plain = false,
                }
            }
            c if c == quote => return Some((j + 1, plain.then_some(value))),
            c => value.push(c),
        }
    }
    None
}

/// The length of the template literal at the start of `rest`, `${ }`
/// nesting included.
fn template(rest: &str) -> Option<usize> {
    let b = rest.as_bytes();
    let mut i = 1;
    let mut depth = 0usize;
    while i < b.len() {
        match b[i] {
            b'\\' => i += 1,
            b'`' if depth == 0 => return Some(i + 1),
            b'$' if depth == 0 && b.get(i + 1) == Some(&b'{') => {
                depth = 1;
                i += 1;
            }
            b'{' if depth > 0 => depth += 1,
            b'}' if depth > 0 => depth -= 1,
            _ => {}
        }
        i += 1;
    }
    None
}

fn is_punct(t: &Token, p: &str) -> bool {
    matches!(t.tok, Tok::Punct(q) if q == p)
}

fn is_ident(t: &Token, name: &str) -> bool {
    matches!(&t.tok, Tok::Ident(n) if n == name)
}

/// The span of the tokens, first to last; `fallback` when there are none.
fn tokens_span(tokens: &[Token], fallback: Span) -> Span {
    match (tokens.first(), tokens.last()) {
        (Some(a), Some(b)) => Span::new(a.start, b.end),
        _ => fallback,
    }
}

fn inexpressible(span: Span, what: &str) -> Refusal {
    Refusal {
        kind: "expression:inexpressible".into(),
        class: Class::Inexpressible,
        reason: format!("spec 0.1 has no {what} (docs/grammar.md)"),
        span,
    }
}

fn unsupported(span: Span, what: &str) -> Refusal {
    Refusal {
        kind: "expression:form".into(),
        class: Class::Unsupported,
        reason: format!("spec 0.1 has the form; the slice does not read it: {what}"),
        span,
    }
}

/// The refusal of the first construct outside the slice in `tokens`:
/// comments first, then forms spec 0.1 lacks, then position rules, then
/// forms the slice does not read.
fn refuse_forms(tokens: &[Token], place: Place, span: Span) -> Option<Refusal> {
    if let Some(t) = tokens.iter().find(|t| t.tok == Tok::Comment) {
        return Some(Refusal {
            kind: "comment".into(),
            class: Class::Unsupported,
            reason: "not in the slice".into(),
            span: Span::new(t.start, t.end),
        });
    }
    for (i, t) in tokens.iter().enumerate() {
        let next = tokens.get(i + 1);
        let prev = i.checked_sub(1).map(|j| &tokens[j]);
        let what = match &t.tok {
            Tok::Punct("=>") => Some("closure"),
            Tok::Punct("|") => Some("closure"),
            Tok::Template => Some("template literal"),
            Tok::Punct("/") => Some("division"),
            Tok::Punct("?") => Some("conditional expression"),
            Tok::Ident(n) if n == "null" => Some("null"),
            Tok::Ident(n) if n == "if" && next.is_some_and(|n| is_punct(n, "(")) => {
                Some("conditional expression")
            }
            Tok::Ident(n)
                if n == "let"
                    && next.is_some_and(|n| is_punct(n, "."))
                    && !prev.is_some_and(|p| is_punct(p, ".")) =>
            {
                Some("local binding")
            }
            Tok::Punct("[")
                if prev.is_some_and(|p| {
                    matches!(p.tok, Tok::Ident(_) | Tok::Str { .. })
                        || is_punct(p, ")")
                        || is_punct(p, "]")
                }) =>
            {
                Some("index")
            }
            Tok::Punct("<")
                if next.is_some_and(|n| {
                    n.start == t.end
                        && (matches!(n.tok, Tok::Ident(_)) || is_punct(n, ">") || is_punct(n, "/"))
                }) =>
            {
                Some("markup inside an expression")
            }
            _ => None,
        };
        if let Some(what) = what {
            return Some(inexpressible(span, what));
        }
    }
    if tokens.first().is_some_and(|t| is_ident(t, "children"))
        && tokens.get(1).is_none_or(|t| is_punct(t, "."))
    {
        return Some(Refusal {
            kind: "composition".into(),
            class: Class::Unsupported,
            reason: "not in the slice: `children`".into(),
            span,
        });
    }
    if place == Place::Child {
        let what = match tokens {
            [
                Token {
                    tok: Tok::Str { .. },
                    ..
                },
            ] => Some("a string-literal child"),
            [
                Token {
                    tok: Tok::Ident(n), ..
                },
                p,
                ..,
            ] if n.starts_with(|c: char| c.is_ascii_uppercase()) && is_punct(p, "(") => {
                Some("a component called as a function")
            }
            [t, ..] if is_punct(t, "...") => Some("a spread child"),
            [t, ..] if is_punct(t, "{") => Some("doubled braces"),
            _ => None,
        };
        if let Some(what) = what {
            return Some(Refusal {
                kind: "text:form".into(),
                class: Class::Unsupported,
                reason: format!(
                    "the slice reads one-line text runs and expression children, not {what}"
                ),
                span,
            });
        }
    }
    for (i, t) in tokens.iter().enumerate() {
        let next = tokens.get(i + 1);
        let prev = i.checked_sub(1).map(|j| &tokens[j]);
        let what = match &t.tok {
            Tok::Punct(
                p @ ("!" | "&&" | "||" | "+" | "-" | "*" | "%" | "===" | "!==" | "&" | "=" | ";"
                | "^" | "~"),
            ) => format!("the operator `{p}`"),
            Tok::Ident(n) if matches!(n.as_str(), "and" | "or" | "not" | "implies") => {
                format!("the operator `{n}`")
            }
            // `count(path)` (D140); the built-in of two arguments and a count
            // of anything but a field path stay unread.
            Tok::Ident(n)
                if n == "count"
                    && next.is_some_and(|n| is_punct(n, "("))
                    && !prev.is_some_and(|p| is_punct(p, ".")) =>
            {
                if count_call(&tokens[i..]).is_some() {
                    continue;
                }
                "a count of anything but one field path, count(path)".into()
            }
            Tok::Ident(_) if next.is_some_and(|n| is_punct(n, "(")) => "a function call".into(),
            // A natural in its canonical digits is an operand (D141); a
            // decimal, a sign, a leading zero or an exponent is not read.
            Tok::Number(digits) if natural(digits).is_some() => {
                if place == Place::Child && tokens.len() == 1 {
                    "a number literal as a whole child".into()
                } else {
                    continue;
                }
            }
            Tok::Number(_) => "a number other than a natural in its canonical digits".into(),
            Tok::Punct("[") => "a list literal".into(),
            Tok::Punct("{") => "an object literal".into(),
            Tok::Punct("...") => "a spread".into(),
            Tok::Str { single: true, .. } => "a single-quoted text".into(),
            Tok::Str { value: None, .. } => "an escape other than `\\\"`, `\\\\` and `\\n`".into(),
            _ => continue,
        };
        return Some(unsupported(span, &what));
    }
    if place == Place::Attribute
        && matches!(
            tokens,
            [Token {
                tok: Tok::Str { .. },
                ..
            }]
        )
    {
        return Some(unsupported(span, "a text literal as a whole expression"));
    }
    None
}

/// The number of tokens of `count(path)` at the start of `tokens`: `count`,
/// `(`, a name, then `.` and a name for each further segment, and `)`.
fn count_call(tokens: &[Token]) -> Option<usize> {
    let ident = |i: usize| matches!(tokens.get(i).map(|t| &t.tok), Some(Tok::Ident(n)) if n != "true" && n != "false");
    if !(is_ident(tokens.first()?, "count") && is_punct(tokens.get(1)?, "(") && ident(2)) {
        return None;
    }
    let mut at = 3;
    while tokens.get(at).is_some_and(|t| is_punct(t, ".")) && ident(at + 1) {
        at += 2;
    }
    is_punct(tokens.get(at)?, ")").then_some(at + 1)
}

/// The value of a natural number's canonical digits: no sign, no leading
/// zero, no fraction, exponent or separator, at most `u64::MAX`.
fn natural(digits: &str) -> Option<u64> {
    let canonical = !digits.is_empty()
        && digits.bytes().all(|b| b.is_ascii_digit())
        && (digits == "0" || !digits.starts_with('0'));
    canonical.then(|| digits.parse().ok()).flatten()
}

struct Cursor<'t> {
    tokens: &'t [Token],
    at: usize,
}

impl<'t> Cursor<'t> {
    fn peek(&self) -> Option<&'t Token> {
        self.tokens.get(self.at)
    }

    fn next(&mut self) -> Option<&'t Token> {
        let t = self.tokens.get(self.at);
        self.at += 1;
        t
    }
}

fn operand(c: &mut Cursor<'_>) -> Option<Expr> {
    if let Some(len) = count_call(&c.tokens[c.at..]) {
        let (first, last) = (&c.tokens[c.at], &c.tokens[c.at + len - 1]);
        c.at += 2;
        let of = operand(c)?;
        c.at += 1;
        return Some(Expr::Count {
            of: Box::new(of),
            span: Span::new(first.start, last.end),
        });
    }
    let t = c.next()?;
    match &t.tok {
        Tok::Ident(n) if n == "true" || n == "false" => Some(Expr::Bool {
            value: n == "true",
            span: Span::new(t.start, t.end),
        }),
        Tok::Ident(n) => {
            let mut segments = vec![n.clone()];
            let mut end = t.end;
            while c.peek().is_some_and(|t| is_punct(t, ".")) {
                c.next();
                match c.next() {
                    Some(Token {
                        tok: Tok::Ident(n),
                        end: e,
                        ..
                    }) if n != "true" && n != "false" => {
                        segments.push(n.clone());
                        end = *e;
                    }
                    _ => return None,
                }
            }
            Some(Expr::Path {
                segments,
                span: Span::new(t.start, end),
            })
        }
        Tok::Str {
            value: Some(v),
            single: false,
        } => Some(Expr::Text {
            value: v.clone(),
            span: Span::new(t.start, t.end),
        }),
        Tok::Number(digits) => Some(Expr::Nat {
            value: natural(digits)?,
            span: Span::new(t.start, t.end),
        }),
        _ => None,
    }
}

fn grammar(tokens: &[Token]) -> Option<Expr> {
    let mut c = Cursor { tokens, at: 0 };
    let left = operand(&mut c)?;
    let op = c.peek().and_then(|t| match t.tok {
        Tok::Punct("==") => Some(CompareOp::Eq),
        Tok::Punct("!=") => Some(CompareOp::Ne),
        Tok::Punct("<") => Some(CompareOp::Lt),
        Tok::Punct("<=") => Some(CompareOp::Le),
        Tok::Punct(">") => Some(CompareOp::Gt),
        Tok::Punct(">=") => Some(CompareOp::Ge),
        _ => None,
    });
    let expr = match op {
        Some(op) => {
            c.next();
            let right = operand(&mut c)?;
            Expr::Compare {
                op,
                span: Span::new(left.span().start as usize, right.span().end as usize),
                left: Box::new(left),
                right: Box::new(right),
            }
        }
        _ => left,
    };
    c.peek().is_none().then_some(expr)
}

fn parse_tokens(tokens: &[Token], place: Place, fallback: Span) -> Result<Expr, Refusal> {
    let span = tokens_span(tokens, fallback);
    if tokens.is_empty() {
        return Err(syntax(
            fallback.start as usize,
            fallback.end as usize,
            "an empty expression",
        ));
    }
    if let Some(refusal) = refuse_forms(tokens, place, span) {
        return Err(refusal);
    }
    grammar(tokens).ok_or_else(|| {
        syntax(
            span.start as usize,
            span.end as usize,
            "a malformed expression",
        )
    })
}

/// The expression `src[start..end]`, the text between a pair of braces.
pub(crate) fn parse(src: &str, start: usize, end: usize, place: Place) -> Result<Expr, Refusal> {
    let tokens = lex(src, start, end)?;
    parse_tokens(&tokens, place, Span::new(start, end))
}

fn event_form(span: Span) -> Refusal {
    Refusal {
        kind: "attribute:event".into(),
        class: Class::Unsupported,
        reason: "the slice reads an action call with named arguments: \
                 action(name: expr, ...)"
            .into(),
        span,
    }
}

/// Whether `src[start..end]` reads as a call with named arguments, a name,
/// `(`, then `)` or a name and `:`: the form of a message
/// (records/console-design.md D83). A call of positional arguments stays a
/// function call, which the slice does not read.
pub(crate) fn is_call(src: &str, start: usize, end: usize) -> bool {
    let Ok(tokens) = lex(src, start, end) else {
        return false;
    };
    let ident = |i: usize| matches!(tokens.get(i).map(|t| &t.tok), Some(Tok::Ident(_)));
    let punct = |i: usize, p: &str| tokens.get(i).is_some_and(|t| is_punct(t, p));
    ident(0) && punct(1, "(") && (punct(2, ")") || (ident(2) && punct(3, ":")))
}

/// The message `src[start..end]` given to a component's parameter:
/// `name(placeholder: expr, ...)`, `name` the Text that holds its text and
/// each argument a placeholder of it, filled when the page is built
/// (records/console-design.md D83). It reads as an action call does.
pub(crate) fn parse_message(src: &str, start: usize, end: usize) -> Result<ActionCall, Refusal> {
    parse_action(src, start, end).map_err(|r| {
        if r.kind == "attribute:event" {
            Refusal {
                kind: "attribute:message".into(),
                class: Class::Unsupported,
                reason: "the slice reads a message with named placeholders: \
                         message(name: expr, ...)"
                    .into(),
                span: r.span,
            }
        } else {
            r
        }
    })
}

/// The action call `src[start..end]`, the text between the braces of an
/// event attribute.
pub(crate) fn parse_action(src: &str, start: usize, end: usize) -> Result<ActionCall, Refusal> {
    let tokens = lex(src, start, end)?;
    let span = tokens_span(&tokens, Span::new(start, end));
    if let Some(t) = tokens.iter().find(|t| t.tok == Tok::Comment) {
        return Err(Refusal {
            kind: "comment".into(),
            class: Class::Unsupported,
            reason: "not in the slice".into(),
            span: Span::new(t.start, t.end),
        });
    }
    let (Some(head), Some(open), Some(close)) = (tokens.first(), tokens.get(1), tokens.last())
    else {
        return Err(event_form(span));
    };
    let Tok::Ident(action) = &head.tok else {
        return Err(event_form(span));
    };
    if !is_punct(open, "(") || !is_punct(close, ")") || tokens.len() < 3 {
        return Err(event_form(span));
    }
    let inner = &tokens[2..tokens.len() - 1];
    let mut parts: Vec<&[Token]> = Vec::new();
    let mut depth = 0i32;
    let mut from = 0;
    for (i, t) in inner.iter().enumerate() {
        match t.tok {
            Tok::Punct("(" | "[" | "{") => depth += 1,
            Tok::Punct(")" | "]" | "}") => depth -= 1,
            Tok::Punct(",") if depth == 0 => {
                parts.push(&inner[from..i]);
                from = i + 1;
            }
            _ => {}
        }
        if depth < 0 {
            return Err(syntax(t.start, t.end, "an unbalanced parenthesis"));
        }
    }
    if depth != 0 {
        return Err(syntax(
            span.start as usize,
            span.end as usize,
            "an unbalanced parenthesis",
        ));
    }
    if !inner.is_empty() {
        parts.push(&inner[from..]);
    }
    let mut arguments: Vec<NamedArgument> = Vec::new();
    for part in parts {
        let (Some(name), Some(colon)) = (part.first(), part.get(1)) else {
            return Err(event_form(tokens_span(part, span)));
        };
        let Tok::Ident(n) = &name.tok else {
            return Err(event_form(tokens_span(part, span)));
        };
        if !is_punct(colon, ":") {
            return Err(event_form(tokens_span(part, span)));
        }
        if arguments.iter().any(|a| &a.name == n) {
            return Err(syntax(
                name.start,
                name.end,
                format!("the argument `{n}` is named twice"),
            ));
        }
        let value = parse_tokens(
            &part[2..],
            Place::Attribute,
            Span::new(colon.end, colon.end),
        )?;
        arguments.push(NamedArgument {
            name: n.clone(),
            name_span: Span::new(name.start, name.end),
            span: Span::new(name.start, value.span().end as usize),
            value,
        });
    }
    Ok(ActionCall {
        action: action.clone(),
        action_span: Span::new(head.start, head.end),
        arguments,
        span,
    })
}

/// The end of the braces that open at `src[open]` (`{`): the offset after
/// the matching `}`, strings, template literals and comments skipped.
pub(crate) fn close_brace(src: &str, open: usize) -> Option<usize> {
    let b = src.as_bytes();
    let mut i = open + 1;
    let mut depth = 1usize;
    while i < b.len() {
        match b[i] {
            b'{' => depth += 1,
            b'}' => {
                depth -= 1;
                if depth == 0 {
                    return Some(i + 1);
                }
            }
            q @ (b'"' | b'\'') => {
                i += 1;
                while i < b.len() && b[i] != q && b[i] != b'\n' {
                    if b[i] == b'\\' {
                        i += 1;
                    }
                    i += 1;
                }
            }
            b'`' => i += template(&src[i..])?.saturating_sub(1),
            b'/' if b.get(i + 1) == Some(&b'*') => {
                i += src[i + 2..].find("*/")? + 3;
            }
            b'/' if b.get(i + 1) == Some(&b'/') => {
                i += src[i..].find('\n').unwrap_or(src.len() - i);
                continue;
            }
            _ => {}
        }
        i += 1;
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    fn p(text: &str) -> Result<Expr, Refusal> {
        parse(text, 0, text.len(), Place::Attribute)
    }

    fn refused(text: &str, place: Place) -> (String, Class) {
        let r = parse(text, 0, text.len(), place).unwrap_err();
        (r.kind, r.class)
    }

    #[test]
    fn slice_forms() {
        assert_eq!(
            p("type.collection").unwrap(),
            Expr::Path {
                segments: vec!["type".into(), "collection".into()],
                span: Span::new(0, 15)
            }
        );
        let Expr::Compare {
            op,
            left,
            right,
            span,
        } = p("move.refusal != \"\"").unwrap()
        else {
            panic!()
        };
        assert_eq!(op, CompareOp::Ne);
        assert_eq!(left.form(), "path");
        assert_eq!(
            *right,
            Expr::Text {
                value: String::new(),
                span: Span::new(16, 18)
            }
        );
        assert_eq!(span, Span::new(0, 18));
        assert_eq!(
            p("false").unwrap(),
            Expr::Bool {
                value: false,
                span: Span::new(0, 5)
            }
        );
        assert_eq!(p(" a.b ").unwrap().span(), Span::new(1, 4));
        assert_eq!(
            p("2").unwrap(),
            Expr::Nat {
                value: 2,
                span: Span::new(0, 1)
            }
        );
        assert_eq!(p("0").unwrap().form(), "natural");
    }

    #[test]
    fn comparisons_order_naturals_and_counts() {
        for (text, op) in [
            ("a == 2", CompareOp::Eq),
            ("a != 0", CompareOp::Ne),
            ("count(report.warnings) > 0", CompareOp::Gt),
            ("a.b >= 10", CompareOp::Ge),
            ("3 < a", CompareOp::Lt),
            ("a <= b", CompareOp::Le),
        ] {
            let Expr::Compare { op: got, span, .. } = p(text).unwrap() else {
                panic!("{text}")
            };
            assert_eq!(got, op, "{text}");
            assert_eq!(span, Span::new(0, text.len()), "{text}");
            assert_eq!(op.symbol(), text.split(' ').nth(1).unwrap(), "{text}");
        }
        assert!(CompareOp::Lt.orders() && !CompareOp::Ne.orders());
        let Expr::Compare { right, .. } = p("count(x) >= 12").unwrap() else {
            panic!()
        };
        assert_eq!(
            *right,
            Expr::Nat {
                value: 12,
                span: Span::new(12, 14)
            }
        );
        // A comparison does not chain, and an operand stands on each side.
        for t in ["a < b < c", "a <", "> 2"] {
            assert_eq!(refused(t, Place::Attribute).0, "syntax", "{t}");
        }
        // A natural is an operand in a child; alone it is text to write.
        assert_eq!(
            parse("a > 2", 0, 5, Place::Child).unwrap().form(),
            "operator"
        );
        let r = parse("2", 0, 1, Place::Child).unwrap_err();
        assert!(
            r.reason.contains("a number literal as a whole child"),
            "{}",
            r.reason
        );
        let r = p("a < 1.5").unwrap_err();
        assert!(
            r.reason
                .contains("a number other than a natural in its canonical digits"),
            "{}",
            r.reason
        );
        // `<` right before a name opens markup, which an expression holds not.
        assert_eq!(
            refused("a <b", Place::Attribute),
            ("expression:inexpressible".into(), Class::Inexpressible)
        );
    }

    #[test]
    fn a_count_reads_one_field_path() {
        assert_eq!(
            p("count(report.warnings)").unwrap(),
            Expr::Count {
                of: Box::new(Expr::Path {
                    segments: vec!["report".into(), "warnings".into()],
                    span: Span::new(6, 21)
                }),
                span: Span::new(0, 22)
            }
        );
        let t = "{count(items)} left";
        assert_eq!(
            parse(t, 1, 13, Place::Child).unwrap().form(),
            "count",
            "a count is a text run's value"
        );
        // A field or a name called count is a path.
        assert_eq!(p("type.count").unwrap().form(), "path");
        assert_eq!(p("count").unwrap().form(), "path");
        for t in [
            "count(a, b)",
            "count(\"x\")",
            "count(count(a))",
            "count()",
            "count(a.)",
        ] {
            let r = parse(t, 0, t.len(), Place::Attribute).unwrap_err();
            assert_eq!(
                (r.kind.as_str(), r.class),
                ("expression:form", Class::Unsupported),
                "{t}"
            );
            assert!(r.reason.contains("count(path)"), "{t}: {}", r.reason);
        }
        let call = parse_action("f(n: count(x.items))", 0, 20).unwrap();
        assert_eq!(call.arguments[0].value.form(), "count");
    }

    #[test]
    fn refusals_by_class() {
        let inexpressible = [
            "let.x",
            "a[0]",
            "xs | map(|x| x)",
            "x => x",
            "`a${b}`",
            "a / b",
            "null",
            "if(a, b, c)",
            "a ? b : c",
            "ok && <X/>",
        ];
        for t in inexpressible {
            assert_eq!(
                refused(t, Place::Attribute),
                ("expression:inexpressible".into(), Class::Inexpressible),
                "{t}"
            );
        }
        let unsupported = [
            "!a",
            "a && b",
            "f(x)",
            "1.5",
            "012",
            "1e3",
            "-1 < a",
            "[a]",
            "'x'",
            "\"x\"",
            "a and b",
            "a + b",
            "a === b",
            "\"\\t\" == a",
        ];
        for t in unsupported {
            assert_eq!(
                refused(t, Place::Attribute),
                ("expression:form".into(), Class::Unsupported),
                "{t}"
            );
        }
        assert_eq!(
            refused("2", Place::Child),
            ("expression:form".into(), Class::Unsupported)
        );
        for t in ["\" \"", "Icon(x)", "...xs", "{x}"] {
            assert_eq!(
                refused(t, Place::Child),
                ("text:form".into(), Class::Unsupported),
                "{t}"
            );
        }
        assert_eq!(
            refused("children", Place::Child),
            ("composition".into(), Class::Unsupported)
        );
        assert_eq!(
            refused("/* c */ a", Place::Child),
            ("comment".into(), Class::Unsupported)
        );
        assert_eq!(
            refused("a ==", Place::Attribute),
            ("syntax".into(), Class::Invalid)
        );
        assert_eq!(
            refused("a b", Place::Attribute),
            ("syntax".into(), Class::Invalid)
        );
    }

    #[test]
    fn action_calls() {
        let t = "fire(id: instance.id, args: form.draft)";
        let call = parse_action(t, 0, t.len()).unwrap();
        assert_eq!(call.action, "fire");
        assert_eq!(call.arguments.len(), 2);
        assert_eq!(call.arguments[1].span, Span::new(22, 38));
        assert_eq!(parse_action("f()", 0, 3).unwrap().arguments, vec![]);
        for t in ["fire(x)", "fire", "a.b(x: y)", "fire(x: y"] {
            let r = parse_action(t, 0, t.len()).unwrap_err();
            assert!(
                r.kind == "attribute:event" || r.kind == "syntax",
                "{t}: {r:?}"
            );
        }
        let r = parse_action("f(x: g(y))", 0, 10).unwrap_err();
        assert_eq!(r.kind, "expression:form");
    }

    #[test]
    fn braces() {
        assert_eq!(close_brace("{a}", 0), Some(3));
        assert_eq!(close_brace("{ \"}\" }x", 0), Some(7));
        assert_eq!(close_brace("{`${a}`}", 0), Some(8));
        assert_eq!(close_brace("{/* } */ a}", 0), Some(11));
        assert_eq!(close_brace("{a", 0), None);
    }
}
