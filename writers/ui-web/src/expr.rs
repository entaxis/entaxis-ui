//! The expressions of `ui::Binding`: the part of spec 0.1's expression
//! language a binding of a screen uses, parsed from its canonical text, and
//! the build-time values they evaluate to.
//!
//! The forms are a field path (`type.collection`), a text, natural or
//! Boolean literal, a decimal literal (`1.5`) and a duration literal
//! (`1500ms`, also `90s`, `2m`, `1h`: a natural and its unit, as spec 0.1
//! writes one, D148), a member (`Failed`), `==` and `!=`, the orderings `<`,
//! `<=`, `>` and `>=` (records/console-design.md D141), `and`, `or`, `not`,
//! `count(e)`, the number of items of a list or entries of a map (D140),
//! `count(path, x)`, the number of items equal to `x` of the list the path
//! reads, or of the values a field has in the items of a list (D178),
//! `present(e)` and `absent(e)`, whether a value is there, which
//! `e != absent` and `e == absent` ask too (D191),
//! and parentheses. A one-name operand of
//! `==` or `!=`, and the one-name value of a count, that the binding does
//! not list among its dependencies is a
//! member (records/console-design.md D21); every other name is the root of a
//! field path. Any other form of spec 0.1 is refused by name, so nothing is
//! evaluated that the runtime would evaluate differently. The name `absent`
//! alone is spec's literal of the absent value: one side of `==` or `!=`,
//! and nowhere else a member or a path, so the compiler refuses the binding
//! that holds it there ([`Ast::names_absent`], D170, D191).

use std::cmp::Ordering;
use std::collections::BTreeMap;
use std::rc::Rc;

use spec_model::builtin::{MAX_NATURAL, decimal_text, parse_decimal};
use spec_model::v2;

/// A parsed binding expression.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) enum Ast {
    Path(Vec<String>),
    Text(String),
    Nat(u64),
    /// A decimal in units of 10^-9, as spec holds one (D148).
    Decimal(u64),
    /// A duration in milliseconds (D148).
    Duration(u64),
    Bool(bool),
    Member(String),
    Eq(Box<Ast>, Box<Ast>),
    Ne(Box<Ast>, Box<Ast>),
    And(Box<Ast>, Box<Ast>),
    Or(Box<Ast>, Box<Ast>),
    Not(Box<Ast>),
    Count(Box<Ast>),
    /// `count(path, x)` (records/console-design.md D178).
    CountOf(Vec<String>, Box<Ast>),
    /// `present(e)` and `e != absent` (records/console-design.md D191).
    Present(Box<Ast>),
    /// `absent(e)` and `e == absent` (D191).
    Absent(Box<Ast>),
    /// `<`, `<=`, `>` or `>=` (records/console-design.md D141).
    Order(Order, Box<Ast>, Box<Ast>),
}

/// An ordering of two values.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Order {
    Lt,
    Le,
    Gt,
    Ge,
}

impl Order {
    /// The operator as spec writes it.
    pub(crate) fn symbol(self) -> &'static str {
        match self {
            Order::Lt => "<",
            Order::Le => "<=",
            Order::Gt => ">",
            Order::Ge => ">=",
        }
    }

    /// The operator's key in the live program.
    pub(crate) fn key(self) -> &'static str {
        match self {
            Order::Lt => "lt",
            Order::Le => "le",
            Order::Gt => "gt",
            Order::Ge => "ge",
        }
    }

    /// Whether `ordering` of the left operand to the right one satisfies it.
    pub(crate) fn holds(self, ordering: Ordering) -> bool {
        match self {
            Order::Lt => ordering.is_lt(),
            Order::Le => ordering.is_le(),
            Order::Gt => ordering.is_gt(),
            Order::Ge => ordering.is_ge(),
        }
    }
}

impl Ast {
    /// The operand as a refusal names it: a field path, a literal in its
    /// canonical text (contracts §1: `1.5`, `1500ms`), a member, a count;
    /// any other expression as `the expression`.
    pub(crate) fn text(&self) -> String {
        match self {
            Ast::Path(p) => p.join("."),
            Ast::Text(s) => format!("{s:?}"),
            Ast::Nat(n) => n.to_string(),
            Ast::Decimal(units) => decimal_text(*units),
            Ast::Duration(ms) => format!("{ms}ms"),
            Ast::Bool(b) => b.to_string(),
            Ast::Member(m) => m.clone(),
            Ast::Count(a) => format!("count({})", a.text()),
            Ast::CountOf(p, x) => format!("count({}, {})", p.join("."), x.text()),
            Ast::Present(a) => format!("present({})", a.text()),
            Ast::Absent(a) => format!("absent({})", a.text()),
            _ => "the expression".into(),
        }
    }

    /// Whether the expression is the name `absent` alone, spec's literal of
    /// the absent value: "Names in expressions resolve in this order: the
    /// name `absent` alone, the absent literal" (spec docs/contracts.md:227
    /// at the writers' pin, §1), and no declaration takes the name (the
    /// same document, Absent values, Reserved).
    fn is_absent(&self) -> bool {
        matches!(self, Ast::Path(path) if path.len() == 1 && path[0] == "absent")
    }

    /// Whether the expression holds the literal `absent` where it is not
    /// one side of `==` or `!=` beside a value: an operand of an ordering,
    /// the argument of a call, beside itself or alone. The parser reads it
    /// there as a path of one name, which it is not, so the compiler
    /// refuses the binding (records/console-design.md D170, D191).
    pub(crate) fn names_absent(&self) -> bool {
        match self {
            Ast::Path(_) => self.is_absent(),
            Ast::Eq(a, b)
            | Ast::Ne(a, b)
            | Ast::And(a, b)
            | Ast::Or(a, b)
            | Ast::Order(_, a, b) => a.names_absent() || b.names_absent(),
            Ast::Not(a) | Ast::Count(a) | Ast::Present(a) | Ast::Absent(a) => a.names_absent(),
            Ast::CountOf(p, x) => (p.len() == 1 && p[0] == "absent") || x.names_absent(),
            Ast::Text(_)
            | Ast::Nat(_)
            | Ast::Decimal(_)
            | Ast::Duration(_)
            | Ast::Bool(_)
            | Ast::Member(_) => false,
        }
    }
}

/// The rule the refusal of a binding that holds the literal `absent` where
/// it asks nothing ends with (D170, D191).
pub(crate) const NO_ABSENT: &str = "`absent` is the literal of the absent value, and a binding \
                                    takes it as one side of `==` or `!=` beside the value it \
                                    asks for";

/// A value known when the page is built: a component argument, the service
/// view of the model, an item of a build-time repetition, a literal.
/// `Absent` is an absent option of the service view or of a call, and the
/// unknown result of an expression: a comparison with one, as the runtime
/// compares a live value, an ordering, `not`, `and` or `or` that has no
/// known result, and a count of a value that is no list. `StoredAbsent` is
/// the absent value a record of the model stores (D170): there is none,
/// and that is known (spec docs/records.md §2), so it equals itself and no
/// other value and shows nothing where a page shows it. A read through it,
/// a count of it, and an ordering, `not`, `and` or `or` that it leaves
/// unknown refuse the page, as every result over a value of a model's
/// record does that is unknown when the page is built (module `compile`),
/// also where it would stand as an operand beside a live value; the absent
/// stored value itself is the runtime's absent value there. A decimal is held
/// in units of 10^-9 and a duration in milliseconds, as spec holds them
/// (contracts §1, Values; D148): no value of the service view is one, only
/// a literal and a stored field of a model's record. `Instance` is a
/// record of the model by its name, which an argument of a page names or a
/// reference holds
/// (records/console-design.md D170): its fields are read from the model
/// when a path names one (module `records`), so a record that names itself
/// through its references is a value too.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) enum PVal {
    Absent,
    StoredAbsent,
    Text(String),
    Nat(u64),
    /// A whole number below 0 (D243); one from 0 is a [`PVal::Nat`].
    Below(i64),
    Decimal(Numeral),
    Number(Real),
    Duration(u64),
    Bool(bool),
    Member(String),
    List(Rc<Vec<PVal>>),
    Record(Rc<BTreeMap<String, PVal>>),
    Instance(Rc<str>),
}

/// A number as binary64 holds it, a `Number` of the language: finite, so any
/// two compare (records/console-design.md D243).
#[derive(Clone, Copy, Debug, PartialEq)]
pub(crate) struct Real(f64);

impl Eq for Real {}

impl Real {
    /// The number `x`, none for one that is not finite.
    pub(crate) fn of(x: f64) -> Option<Real> {
        x.is_finite().then_some(Real(x))
    }

    pub(crate) fn value(self) -> f64 {
        self.0
    }
}

/// A decimal: its units of 10^-9, by which it is compared, and its text. The
/// text is the canonical numeral, or the one an evaluated value has, which
/// keeps its zeros and may have no point (`1.50`, `12`; spec 01 §8.5.6).
#[derive(Clone, Debug)]
pub(crate) struct Numeral {
    units: i128,
    written: Option<Rc<str>>,
}

impl Numeral {
    /// The decimal the numeral `text` writes, also one below 0, and none with
    /// more than nine digits after its point.
    pub(crate) fn written(text: &str) -> Option<Numeral> {
        let (sign, digits) = match text.strip_prefix('-') {
            Some(digits) => (-1, digits),
            None => (1, text),
        };
        let units = if digits.contains('.') {
            parse_decimal(digits)?
        } else {
            parse_decimal(&format!("{digits}.0"))?
        };
        Some(Numeral {
            units: sign * i128::from(units),
            written: Some(text.into()),
        })
    }

    /// Its canonical numeral, by which the program compares it (contracts
    /// §1, Values; D148).
    pub(crate) fn canonical(&self) -> String {
        let size = u64::try_from(self.units.unsigned_abs()).expect("the units of a decimal");
        let sign = if self.units < 0 { "-" } else { "" };
        format!("{sign}{}", decimal_text(size))
    }

    fn shown(&self) -> String {
        match &self.written {
            Some(text) => text.to_string(),
            None => self.canonical(),
        }
    }
}

impl From<u64> for Numeral {
    fn from(units: u64) -> Numeral {
        Numeral {
            units: units.into(),
            written: None,
        }
    }
}

impl PartialEq for Numeral {
    fn eq(&self, other: &Numeral) -> bool {
        self.units == other.units
    }
}

impl Eq for Numeral {}

impl PartialOrd for Numeral {
    fn partial_cmp(&self, other: &Numeral) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for Numeral {
    fn cmp(&self, other: &Numeral) -> Ordering {
        self.units.cmp(&other.units)
    }
}

impl PVal {
    pub(crate) fn text(s: impl Into<String>) -> PVal {
        PVal::Text(s.into())
    }

    pub(crate) fn list(items: Vec<PVal>) -> PVal {
        PVal::List(Rc::new(items))
    }

    pub(crate) fn record(fields: Vec<(&str, PVal)>) -> PVal {
        PVal::Record(Rc::new(
            fields
                .into_iter()
                .map(|(k, v)| (k.to_string(), v))
                .collect(),
        ))
    }

    /// The truth value: a Boolean, else unknown.
    pub(crate) fn truth(&self) -> Option<bool> {
        match self {
            PVal::Bool(b) => Some(*b),
            _ => None,
        }
    }

    /// The text a run shows for a scalar; a list or a record has none.
    pub(crate) fn shown(&self) -> Option<String> {
        match self {
            PVal::Absent | PVal::StoredAbsent => Some(String::new()),
            PVal::Text(s) | PVal::Member(s) => Some(s.clone()),
            PVal::Nat(n) => Some(n.to_string()),
            PVal::Below(n) => Some(n.to_string()),
            // Their canonical texts (contracts §1, Values; D148), an
            // evaluated decimal by its own. A page that runs shows a Number
            // of an answer the same way (`text2` of runtime/app.js).
            PVal::Decimal(n) => Some(n.shown()),
            PVal::Number(x) => Some(v2::Value::Number { value: x.value() }.canonical()),
            PVal::Duration(ms) => Some(format!("{ms}ms")),
            PVal::Bool(b) => Some(b.to_string()),
            PVal::List(_) | PVal::Record(_) | PVal::Instance(_) => None,
        }
    }

    /// The kind of the value as a comparison names it (D148): `Natural`, any
    /// whole number, `Decimal`, `Number`, `Duration`, `Text`, `Bool`, `member`, `list` or
    /// `record`; none for an absent value, which is of every kind.
    pub(crate) fn kind(&self) -> Option<&'static str> {
        Some(match self {
            PVal::Absent | PVal::StoredAbsent => return None,
            PVal::Text(_) => "Text",
            PVal::Nat(_) | PVal::Below(_) => "Natural",
            PVal::Decimal(_) => "Decimal",
            PVal::Number(_) => "Number",
            PVal::Duration(_) => "Duration",
            PVal::Bool(_) => "Bool",
            PVal::Member(_) => "member",
            PVal::List(_) => "list",
            PVal::Record(_) | PVal::Instance(_) => "record",
        })
    }

    /// `count` of contracts §3: the number of items of a list; unknown for
    /// an absent value and for any other kind (no build-time value is a
    /// map). Over a value of a model's record the compiler shows no such
    /// unknown: it refuses the count of an absent stored value and of a
    /// path whose type has no number of items before it asks, and an
    /// unknown count of any other such value after (D170).
    pub(crate) fn count(&self) -> PVal {
        match self {
            PVal::List(items) => PVal::Nat(items.len() as u64),
            _ => PVal::Absent,
        }
    }

    /// `count` of two arguments (records/console-design.md D178): the number
    /// of items of a list equal to `value`; unknown for a value that is no
    /// list, and where an equality is unknown.
    pub(crate) fn count_of(&self, value: &PVal) -> PVal {
        let PVal::List(items) = self else {
            return PVal::Absent;
        };
        let mut n = 0;
        for item in items.iter() {
            match item.same(value) {
                Some(true) => n += 1,
                Some(false) => {}
                None => return PVal::Absent,
            }
        }
        PVal::Nat(n)
    }

    /// Three-valued equality of contracts §3: false between values of
    /// different kinds. The absent value a record stores equals itself and
    /// no other value (spec docs/records.md §2.4, row `a == b`). An absent
    /// option of the service view stays unknown beside any value, as the
    /// runtime compares a live one.
    pub(crate) fn same(&self, other: &PVal) -> Option<bool> {
        if let Some(place) = self.beside(other) {
            return Some(place.is_eq());
        }
        match (self, other) {
            (PVal::Absent, _) | (_, PVal::Absent) => None,
            (PVal::StoredAbsent, PVal::StoredAbsent) => Some(true),
            (PVal::Text(a), PVal::Text(b)) | (PVal::Member(a), PVal::Member(b)) => Some(a == b),
            (PVal::Duration(a), PVal::Duration(b)) => Some(a == b),
            (PVal::Decimal(a), PVal::Decimal(b)) => Some(a == b),
            (PVal::Bool(a), PVal::Bool(b)) => Some(a == b),
            (PVal::List(a), PVal::List(b)) => Some(a == b),
            (PVal::Record(a), PVal::Record(b)) => Some(a == b),
            // Two references are the same when they name one instance.
            (PVal::Instance(a), PVal::Instance(b)) => Some(a == b),
            _ => Some(false),
        }
    }

    /// Where this number stands beside the number `other`, as the language
    /// compares them (01 §9.4.1): two whole ones by their digits, one with a
    /// fraction and any other as binary64; none for any other pair. A
    /// decimal is compared with a decimal alone.
    fn beside(&self, other: &PVal) -> Option<Ordering> {
        let whole = |v: &PVal| match v {
            PVal::Nat(n) => Some(i128::from(*n)),
            PVal::Below(n) => Some(i128::from(*n)),
            _ => None,
        };
        let real = |v: &PVal| match v {
            PVal::Nat(n) => Some(*n as f64),
            PVal::Below(n) => Some(*n as f64),
            PVal::Number(x) => Some(x.value()),
            _ => None,
        };
        match (whole(self), whole(other)) {
            (Some(a), Some(b)) => Some(a.cmp(&b)),
            _ => real(self)?.partial_cmp(&real(other)?),
        }
    }

    /// Whether `order` holds between this value and `other`, as contracts §3
    /// orders values: two numbers ([`PVal::beside`]), two decimals or two
    /// durations (D148; no value of the service view is a decimal or a
    /// duration, only a literal); unknown for any other pair, an absent value
    /// among them.
    pub(crate) fn ordered(&self, order: Order, other: &PVal) -> Option<bool> {
        if let Some(place) = self.beside(other) {
            return Some(order.holds(place));
        }
        match (self, other) {
            (PVal::Duration(a), PVal::Duration(b)) => Some(order.holds(a.cmp(b))),
            (PVal::Decimal(a), PVal::Decimal(b)) => Some(order.holds(a.cmp(b))),
            _ => None,
        }
    }

    /// Where this value stands beside `other` when records are put in order
    /// (records/console-design.md D189): false before true, a text by its
    /// characters, a number and a duration by its size; none for any other
    /// pair.
    pub(crate) fn place(&self, other: &PVal) -> Option<Ordering> {
        match (self, other) {
            (PVal::Bool(a), PVal::Bool(b)) => Some(a.cmp(b)),
            (PVal::Text(a), PVal::Text(b)) => Some(a.cmp(b)),
            (PVal::Duration(a), PVal::Duration(b)) => Some(a.cmp(b)),
            (PVal::Decimal(a), PVal::Decimal(b)) => Some(a.cmp(b)),
            _ => self.beside(other),
        }
    }
}

pub(crate) fn from_truth(t: Option<bool>) -> PVal {
    t.map_or(PVal::Absent, PVal::Bool)
}

pub(crate) fn and(a: Option<bool>, b: Option<bool>) -> Option<bool> {
    match (a, b) {
        (Some(false), _) | (_, Some(false)) => Some(false),
        (Some(true), Some(true)) => Some(true),
        _ => None,
    }
}

pub(crate) fn or(a: Option<bool>, b: Option<bool>) -> Option<bool> {
    match (a, b) {
        (Some(true), _) | (_, Some(true)) => Some(true),
        (Some(false), Some(false)) => Some(false),
        _ => None,
    }
}

/// What a count takes, as a refusal says it.
const COUNTS: &str = "`count` takes one argument or two: count(e), the items of a list or the \
                      entries of a map, or count(path, x), the items equal to `x`";

/// Parses `text`; `dependencies` are the field paths the binding lists.
pub(crate) fn parse(text: &str, dependencies: &[&str]) -> Result<Ast, String> {
    let tokens = lex(text)?;
    let mut p = Parser {
        tokens,
        at: 0,
        dependencies,
    };
    let ast = p.or()?;
    if p.at != p.tokens.len() {
        return Err(format!(
            "`{text}`: {} is outside the expressions ui-web evaluates",
            p.tokens[p.at].describe()
        ));
    }
    Ok(ast)
}

#[derive(Clone, Debug, PartialEq, Eq)]
enum Tok {
    Name(String),
    Text(String),
    Nat(u64),
    Decimal(u64),
    Duration(u64),
    Dot,
    EqEq,
    Ne,
    Cmp(Order),
    Open,
    Close,
    Other(String),
}

impl Tok {
    fn describe(&self) -> String {
        match self {
            Tok::Name(n) => format!("`{n}`"),
            Tok::Text(_) => "a text literal".into(),
            Tok::Nat(n) => format!("`{n}`"),
            Tok::Decimal(units) => format!("`{}`", decimal_text(*units)),
            Tok::Duration(ms) => format!("`{ms}ms`"),
            Tok::Dot => "`.`".into(),
            Tok::EqEq => "`==`".into(),
            Tok::Ne => "`!=`".into(),
            Tok::Cmp(o) => format!("`{}`", o.symbol()),
            Tok::Open => "`(`".into(),
            Tok::Close => "`)`".into(),
            Tok::Other(s) => format!("`{s}`"),
        }
    }
}

fn lex(text: &str) -> Result<Vec<Tok>, String> {
    let chars: Vec<char> = text.chars().collect();
    let mut out = Vec::new();
    let mut i = 0;
    while i < chars.len() {
        let c = chars[i];
        if c.is_whitespace() {
            i += 1;
        } else if c.is_ascii_alphabetic() || c == '_' {
            let start = i;
            while i < chars.len() && (chars[i].is_ascii_alphanumeric() || chars[i] == '_') {
                i += 1;
            }
            out.push(Tok::Name(chars[start..i].iter().collect()));
        } else if c.is_ascii_digit() {
            let (tok, len) = number(&chars[i..], text)?;
            out.push(tok);
            i += len;
        } else if c == '"' {
            i += 1;
            let mut s = String::new();
            loop {
                match chars.get(i) {
                    None => return Err(format!("`{text}`: an unterminated text literal")),
                    Some('"') => {
                        i += 1;
                        break;
                    }
                    Some('\\') => {
                        match chars.get(i + 1) {
                            Some('"') => s.push('"'),
                            Some('\\') => s.push('\\'),
                            Some('n') => s.push('\n'),
                            _ => {
                                return Err(format!("`{text}`: an escape spec 0.1 does not write"));
                            }
                        }
                        i += 2;
                    }
                    Some(&ch) => {
                        s.push(ch);
                        i += 1;
                    }
                }
            }
            out.push(Tok::Text(s));
        } else if text[char_offset(&chars, i)..].starts_with("==") {
            out.push(Tok::EqEq);
            i += 2;
        } else if text[char_offset(&chars, i)..].starts_with("!=") {
            out.push(Tok::Ne);
            i += 2;
        } else if let Some(o) = [Order::Le, Order::Ge, Order::Lt, Order::Gt]
            .into_iter()
            .find(|o| text[char_offset(&chars, i)..].starts_with(o.symbol()))
        {
            out.push(Tok::Cmp(o));
            i += o.symbol().len();
        } else {
            let t = match c {
                '.' => Tok::Dot,
                '(' => Tok::Open,
                ')' => Tok::Close,
                other => Tok::Other(other.to_string()),
            };
            out.push(t);
            i += 1;
        }
    }
    Ok(out)
}

/// The number at the start of `chars`, a token of `text`, and its length in
/// characters: a natural, a decimal (digits, a point and digits, spec's
/// lexer: `1.5`, also `1.50`, which spec reads as `1.5`) or a duration (a
/// natural directly followed by `ms`, `s`, `m` or `h`, as spec 0.1 writes
/// one: `1500ms`, `90s`), each in spec's range (contracts §1, Values;
/// records/console-design.md D148); any other literal is refused by name.
fn number(chars: &[char], text: &str) -> Result<(Tok, usize), String> {
    let literal: String = chars
        .iter()
        .take_while(|c| c.is_ascii_alphanumeric() || **c == '_' || **c == '.')
        .collect();
    let digits = chars.iter().take_while(|c| c.is_ascii_digit()).count();
    let whole: String = chars[..digits].iter().collect();
    let refuse = || {
        format!(
            "`{text}`: only natural, decimal and duration literals are evaluated, not \
             `{literal}`; a decimal is digits, a point and digits, and a duration a natural and \
             its unit, such as 1500ms"
        )
    };
    if chars.get(digits) == Some(&'.') {
        let fraction = chars[digits + 1..]
            .iter()
            .take_while(|c| c.is_ascii_digit())
            .count();
        let len = digits + 1 + fraction;
        if fraction == 0 || literal.chars().count() != len {
            return Err(refuse());
        }
        let numeral: String = chars[..len].iter().collect();
        let units = parse_decimal(&numeral).ok_or_else(|| {
            format!(
                "`{text}`: {numeral} is no decimal of spec 0.1, a multiple of 10^-9 from 0 to \
                 9223372036.854775807"
            )
        })?;
        return Ok((Tok::Decimal(units), len));
    }
    let factor = match &literal[digits..] {
        "" => None,
        "ms" => Some(1),
        "s" => Some(1_000),
        "m" => Some(60_000),
        "h" => Some(3_600_000),
        _ => return Err(refuse()),
    };
    let n = whole
        .parse::<u64>()
        .map_err(|_| format!("`{text}`: {whole} is no natural of spec 0.1"))?;
    let tok = match factor {
        None => Tok::Nat(n),
        Some(f) => Tok::Duration(
            n.checked_mul(f)
                .filter(|ms| *ms <= MAX_NATURAL)
                .ok_or_else(|| format!("`{text}`: {literal} is above 9223372036854775807ms"))?,
        ),
    };
    Ok((tok, literal.chars().count()))
}

fn char_offset(chars: &[char], i: usize) -> usize {
    chars[..i].iter().map(|c| c.len_utf8()).sum()
}

struct Parser<'d> {
    tokens: Vec<Tok>,
    at: usize,
    dependencies: &'d [&'d str],
}

impl Parser<'_> {
    fn peek(&self) -> Option<&Tok> {
        self.tokens.get(self.at)
    }

    fn keyword(&self, word: &str) -> bool {
        matches!(self.peek(), Some(Tok::Name(n)) if n == word)
    }

    fn or(&mut self) -> Result<Ast, String> {
        let mut left = self.and()?;
        while self.keyword("or") {
            self.at += 1;
            let right = self.and()?;
            left = Ast::Or(Box::new(left), Box::new(right));
        }
        Ok(left)
    }

    fn and(&mut self) -> Result<Ast, String> {
        let mut left = self.not()?;
        while self.keyword("and") {
            self.at += 1;
            let right = self.not()?;
            left = Ast::And(Box::new(left), Box::new(right));
        }
        Ok(left)
    }

    fn not(&mut self) -> Result<Ast, String> {
        if self.keyword("not") {
            self.at += 1;
            return Ok(Ast::Not(Box::new(self.not()?)));
        }
        self.comparison()
    }

    fn comparison(&mut self) -> Result<Ast, String> {
        let left = self.atom()?;
        let op = match self.peek() {
            Some(Tok::EqEq) => true,
            Some(Tok::Ne) => false,
            // An ordering's operands are values, never members (D141).
            Some(&Tok::Cmp(order)) => {
                self.at += 1;
                let right = self.atom()?;
                return Ok(Ast::Order(order, Box::new(left), Box::new(right)));
            }
            _ => return Ok(left),
        };
        self.at += 1;
        let right = self.atom()?;
        // `x == absent` is true exactly when `x` is absent (spec
        // docs/records.md §2.4, row `a == b`), as `absent(x)` is (D191).
        let asked = match (left.is_absent(), right.is_absent()) {
            (false, false) => None,
            (true, false) => Some(&right),
            _ => Some(&left),
        };
        if let Some(asked) = asked {
            let asked = Box::new(asked.clone());
            return Ok(if op {
                Ast::Absent(asked)
            } else {
                Ast::Present(asked)
            });
        }
        let (l, r) = (self.operand(left), self.operand(right));
        Ok(if op {
            Ast::Eq(Box::new(l), Box::new(r))
        } else {
            Ast::Ne(Box::new(l), Box::new(r))
        })
    }

    /// A one-name operand that is no listed dependency is a member.
    fn operand(&self, ast: Ast) -> Ast {
        match ast {
            Ast::Path(p) if p.len() == 1 && !self.dependencies.contains(&p[0].as_str()) => {
                Ast::Member(p[0].clone())
            }
            other => other,
        }
    }

    fn atom(&mut self) -> Result<Ast, String> {
        let Some(tok) = self.peek().cloned() else {
            return Err("an expression ends early".into());
        };
        self.at += 1;
        match tok {
            Tok::Name(n) if n == "true" => Ok(Ast::Bool(true)),
            Tok::Name(n) if n == "false" => Ok(Ast::Bool(false)),
            Tok::Name(n) if matches!(n.as_str(), "and" | "or" | "not" | "implies") => {
                Err(format!("`{n}` where an operand is expected"))
            }
            Tok::Name(n) if n == "count" && self.peek() == Some(&Tok::Open) => {
                self.at += 1;
                let inner = self.or()?;
                if self.peek() == Some(&Tok::Other(",".into())) {
                    self.at += 1;
                    let value = self.atom()?;
                    let value = self.operand(value);
                    let Ast::Path(path) = inner else {
                        return Err(format!("{COUNTS}: the list is a field path"));
                    };
                    if self.peek() != Some(&Tok::Close) {
                        return Err(COUNTS.into());
                    }
                    self.at += 1;
                    return Ok(Ast::CountOf(path, Box::new(value)));
                }
                if self.peek() != Some(&Tok::Close) {
                    return Err(COUNTS.into());
                }
                self.at += 1;
                Ok(Ast::Count(Box::new(inner)))
            }
            Tok::Name(n)
                if matches!(n.as_str(), "present" | "absent")
                    && self.peek() == Some(&Tok::Open) =>
            {
                self.at += 1;
                let inner = Box::new(self.or()?);
                if self.peek() != Some(&Tok::Close) {
                    return Err(format!(
                        "`{n}` takes one argument: {n}(e), whether a value is there"
                    ));
                }
                self.at += 1;
                Ok(if n == "present" {
                    Ast::Present(inner)
                } else {
                    Ast::Absent(inner)
                })
            }
            Tok::Name(n) => {
                if self.peek() == Some(&Tok::Open) {
                    return Err(format!(
                        "the call `{n}(...)` is outside the expressions ui-web evaluates"
                    ));
                }
                let mut path = vec![n];
                while self.peek() == Some(&Tok::Dot) {
                    self.at += 1;
                    match self.peek().cloned() {
                        Some(Tok::Name(f)) => {
                            self.at += 1;
                            path.push(f);
                        }
                        _ => return Err("a field path ends in `.`".into()),
                    }
                }
                Ok(Ast::Path(path))
            }
            Tok::Text(s) => Ok(Ast::Text(s)),
            Tok::Nat(n) => Ok(Ast::Nat(n)),
            Tok::Decimal(units) => Ok(Ast::Decimal(units)),
            Tok::Duration(ms) => Ok(Ast::Duration(ms)),
            Tok::Open => {
                let inner = self.or()?;
                if self.peek() != Some(&Tok::Close) {
                    return Err("a `(` is not closed".into());
                }
                self.at += 1;
                Ok(inner)
            }
            other => Err(format!(
                "{} is outside the expressions ui-web evaluates",
                other.describe()
            )),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn path(p: &str) -> Ast {
        Ast::Path(p.split('.').map(String::from).collect())
    }

    #[test]
    fn the_console_expressions_parse() {
        assert_eq!(
            parse("type.fields", &["type.fields"]),
            Ok(path("type.fields"))
        );
        assert_eq!(
            parse("list.phase == Failed", &["list.phase"]),
            Ok(Ast::Eq(
                Box::new(path("list.phase")),
                Box::new(Ast::Member("Failed".into()))
            ))
        );
        assert_eq!(
            parse("move.refusal != \"\"", &["move.refusal"]),
            Ok(Ast::Ne(
                Box::new(path("move.refusal")),
                Box::new(Ast::Text(String::new()))
            ))
        );
        assert_eq!(parse("false", &[]), Ok(Ast::Bool(false)));
        assert_eq!(parse("refusal", &["refusal"]), Ok(path("refusal")));
    }

    #[test]
    fn a_listed_name_is_a_path_and_an_unlisted_one_a_member() {
        assert_eq!(
            parse("a == b", &["a", "b"]),
            Ok(Ast::Eq(Box::new(path("a")), Box::new(path("b"))))
        );
        assert_eq!(
            parse("a == b", &["a"]),
            Ok(Ast::Eq(
                Box::new(path("a")),
                Box::new(Ast::Member("b".into()))
            ))
        );
    }

    #[test]
    fn operators_bind_as_spec_binds_them() {
        assert_eq!(
            parse("not a or b and c == 1", &["a", "b", "c"]),
            Ok(Ast::Or(
                Box::new(Ast::Not(Box::new(path("a")))),
                Box::new(Ast::And(
                    Box::new(path("b")),
                    Box::new(Ast::Eq(Box::new(path("c")), Box::new(Ast::Nat(1))))
                ))
            ))
        );
        assert_eq!(
            parse("(a or b) and \"x\\\"y\" != c", &["a", "b", "c"]),
            Ok(Ast::And(
                Box::new(Ast::Or(Box::new(path("a")), Box::new(path("b")))),
                Box::new(Ast::Ne(
                    Box::new(Ast::Text("x\"y".into())),
                    Box::new(path("c"))
                ))
            ))
        );
    }

    #[test]
    fn other_forms_are_refused_by_name() {
        for (text, part) in [
            ("length(a)", "length(...)"),
            ("count(a, b, c)", "one argument or two"),
            ("count(1, b)", "the list is a field path"),
            ("a + 1", "`+`"),
            ("a < 1.5s", "not `1.5s`"),
            ("a < 2d", "not `2d`"),
            ("a < 1e3", "not `1e3`"),
            ("a < 0.0000000001", "is no decimal of spec 0.1"),
            ("a < 9223372036854776s", "is above 9223372036854775807ms"),
            ("a implies b", "`implies`"),
            ("[a]", "`[`"),
        ] {
            let e = parse(text, &["a", "b"]).expect_err(text);
            assert!(e.contains(part), "{text}: {e}");
        }
    }

    #[test]
    fn a_count_counts_a_list_and_nothing_else() {
        assert_eq!(
            parse("count(report.warnings)", &["report.warnings"]),
            Ok(Ast::Count(Box::new(path("report.warnings"))))
        );
        let list = PVal::list(vec![PVal::text("a"), PVal::text("b")]);
        assert_eq!(list.count(), PVal::Nat(2));
        assert_eq!(PVal::list(vec![]).count(), PVal::Nat(0));
        assert_eq!(PVal::Absent.count(), PVal::Absent);
        assert_eq!(PVal::text("ab").count(), PVal::Absent, "unknown for a text");
    }

    /// `count(path, x)` (D178): a one-name value that is no dependency is a
    /// member; the count is three-valued as the equality is.
    #[test]
    fn a_count_of_a_value_counts_the_items_equal_to_it() {
        let of = |p: &str| p.split('.').map(String::from).collect::<Vec<_>>();
        assert_eq!(
            parse("count(gaps.status, Open)", &["gaps.status"]),
            Ok(Ast::CountOf(
                of("gaps.status"),
                Box::new(Ast::Member("Open".into()))
            ))
        );
        assert_eq!(
            parse("count(r.uses, focus) > 0", &["r.uses", "focus"]),
            Ok(Ast::Order(
                Order::Gt,
                Box::new(Ast::CountOf(of("r.uses"), Box::new(path("focus")))),
                Box::new(Ast::Nat(0))
            ))
        );
        let member = |m: &str| PVal::Member(m.into());
        let list = PVal::list(vec![member("Open"), member("Done"), member("Open")]);
        assert_eq!(list.count_of(&member("Open")), PVal::Nat(2));
        assert_eq!(list.count_of(&PVal::text("Open")), PVal::Nat(0));
        assert_eq!(list.count_of(&PVal::Absent), PVal::Absent);
        assert_eq!(PVal::list(vec![]).count_of(&PVal::Absent), PVal::Nat(0));
        let stored = PVal::list(vec![PVal::StoredAbsent, member("Open")]);
        assert_eq!(stored.count_of(&member("Open")), PVal::Nat(1));
        assert_eq!(member("Open").count_of(&member("Open")), PVal::Absent);
    }

    #[test]
    fn comparison_is_three_valued() {
        assert_eq!(PVal::Absent.same(&PVal::text("")), None);
        assert_eq!(PVal::text("a").same(&PVal::Member("a".into())), Some(false));
        assert_eq!(PVal::Nat(2).same(&PVal::Nat(2)), Some(true));
        assert_eq!(and(Some(false), None), Some(false));
        assert_eq!(and(Some(true), None), None);
        assert_eq!(or(Some(true), None), Some(true));
        assert_eq!(or(Some(false), None), None);
    }

    #[test]
    fn the_absent_value_a_record_stores_is_decided() {
        // It equals itself and no other value (spec docs/records.md §2.4,
        // row `a == b`).
        assert_eq!(PVal::StoredAbsent.same(&PVal::StoredAbsent), Some(true));
        assert_eq!(PVal::StoredAbsent.same(&PVal::text("")), Some(false));
        assert_eq!(PVal::Nat(0).same(&PVal::StoredAbsent), Some(false));
        // Beside an absent option of the service view the comparison stays
        // unknown, as the runtime compares a live value.
        assert_eq!(PVal::StoredAbsent.same(&PVal::Absent), None);
        assert_eq!(PVal::Absent.same(&PVal::StoredAbsent), None);
        // A page shows nothing for it; it is of no kind, no Boolean and no
        // number.
        assert_eq!(PVal::StoredAbsent.shown(), Some(String::new()));
        assert_eq!(PVal::StoredAbsent.kind(), None);
        assert_eq!(PVal::StoredAbsent.truth(), None);
        assert_eq!(PVal::StoredAbsent.ordered(Order::Lt, &PVal::Nat(1)), None);
    }

    #[test]
    fn a_question_of_presence_has_a_call_and_a_comparison() {
        let listed: [&[&str]; 2] = [&["x"], &["x", "absent"]];
        let x = || Box::new(path("x"));
        for dependencies in listed {
            for (text, ast) in [
                ("absent(x)", Ast::Absent(x())),
                ("x == absent", Ast::Absent(x())),
                ("absent == x", Ast::Absent(x())),
                ("present(x)", Ast::Present(x())),
                ("x != absent", Ast::Present(x())),
                ("not absent(x)", Ast::Not(Box::new(Ast::Absent(x())))),
                (
                    "present(x) and x.y == 1",
                    Ast::And(
                        Box::new(Ast::Present(x())),
                        Box::new(Ast::Eq(Box::new(path("x.y")), Box::new(Ast::Nat(1)))),
                    ),
                ),
            ] {
                assert_eq!(parse(text, dependencies), Ok(ast), "{text}");
            }
        }
        // A name beside the literal is the value asked for, never a member.
        assert_eq!(
            parse("y == absent", &["x"]),
            Ok(Ast::Absent(Box::new(path("y"))))
        );
        assert!(parse("absent(x, y)", &["x", "y"]).is_err());
        assert!(parse("present()", &["x"]).is_err());
    }

    #[test]
    fn the_name_absent_alone_is_found_where_it_asks_nothing() {
        // The parser reads it as a path of one name there, whether or not
        // the binding lists it among its dependencies.
        let listed: [&[&str]; 2] = [&["x"], &["x", "absent"]];
        for dependencies in listed {
            for text in [
                "absent == absent",
                "x < absent",
                "not (x < absent)",
                "count(absent)",
                "absent(absent)",
                "absent",
            ] {
                let ast = parse(text, dependencies).expect(text);
                assert!(ast.names_absent(), "{text}");
            }
            // A member spelled otherwise, a field of that name below a path
            // and a text are not the literal.
            for text in [
                "x == Absent",
                "x.absent == 1",
                "x == \"absent\"",
                "x and true",
                "x == absent",
                "absent(x)",
            ] {
                let ast = parse(text, dependencies).expect(text);
                assert!(!ast.names_absent(), "{text}");
            }
        }
    }

    #[test]
    fn orderings_parse_as_spec_binds_them_and_order_naturals() {
        assert_eq!(
            parse("count(a) > 0 and b <= 3", &["a", "b"]),
            Ok(Ast::And(
                Box::new(Ast::Order(
                    Order::Gt,
                    Box::new(Ast::Count(Box::new(path("a")))),
                    Box::new(Ast::Nat(0))
                )),
                Box::new(Ast::Order(
                    Order::Le,
                    Box::new(path("b")),
                    Box::new(Ast::Nat(3))
                ))
            ))
        );
        for (text, order) in [
            ("a < b", Order::Lt),
            ("a <= b", Order::Le),
            ("a > b", Order::Gt),
            ("a >= b", Order::Ge),
        ] {
            assert_eq!(
                parse(text, &["a", "b"]),
                Ok(Ast::Order(order, Box::new(path("a")), Box::new(path("b")))),
                "{text}"
            );
        }
        // A one-name operand of an ordering stays a path: a member has no order.
        assert_eq!(
            parse("a < b", &["a"]),
            Ok(Ast::Order(
                Order::Lt,
                Box::new(path("a")),
                Box::new(path("b"))
            ))
        );
        let (two, three) = (PVal::Nat(2), PVal::Nat(3));
        assert_eq!(two.ordered(Order::Lt, &three), Some(true));
        assert_eq!(two.ordered(Order::Le, &two), Some(true));
        assert_eq!(two.ordered(Order::Gt, &three), Some(false));
        assert_eq!(three.ordered(Order::Ge, &two), Some(true));
        assert_eq!(PVal::Absent.ordered(Order::Lt, &two), None);
        assert_eq!(
            PVal::text("1").ordered(Order::Lt, &two),
            None,
            "unknown across kinds"
        );
        assert_eq!(PVal::text("a").ordered(Order::Lt, &PVal::text("b")), None);
    }

    /// A decimal and a duration literal as spec writes them (D148): the
    /// decimal held in units of 10^-9, its canonical numeral its text, and
    /// the duration in milliseconds, `1500ms` its text; each orders and
    /// equals values of its own kind only.
    #[test]
    fn decimal_and_duration_literals_parse_and_order_their_own_kind() {
        assert_eq!(
            parse("a.share >= 0.75", &["a.share"]),
            Ok(Ast::Order(
                Order::Ge,
                Box::new(path("a.share")),
                Box::new(Ast::Decimal(750_000_000))
            ))
        );
        for (text, ms) in [
            ("1500ms", 1_500),
            ("90s", 90_000),
            ("2m", 120_000),
            ("1h", 3_600_000),
            ("0ms", 0),
            ("9223372036854775807ms", MAX_NATURAL),
        ] {
            assert_eq!(
                parse(&format!("a > {text}"), &["a"]),
                Ok(Ast::Order(
                    Order::Gt,
                    Box::new(path("a")),
                    Box::new(Ast::Duration(ms))
                )),
                "{text}"
            );
        }
        // A decimal's numeral may hold trailing zeros, as spec reads one.
        assert_eq!(parse("1.50", &[]), Ok(Ast::Decimal(1_500_000_000)));
        assert_eq!(Ast::Decimal(1_500_000_000).text(), "1.5");
        assert_eq!(Ast::Decimal(1_000_000_000).text(), "1.0");
        assert_eq!(Ast::Duration(1_500).text(), "1500ms");
        let decimal = |units: u64| PVal::Decimal(units.into());
        let (d, e) = (decimal(1_500_000_000), decimal(250_000_000));
        assert_eq!(d.ordered(Order::Gt, &e), Some(true));
        assert_eq!(d.ordered(Order::Le, &d), Some(true));
        assert_eq!(d.same(&decimal(1_500_000_000)), Some(true));
        assert_eq!(d.shown().as_deref(), Some("1.5"));
        // An evaluated decimal keeps its text and is compared by its value.
        let written = |text: &str| Numeral::written(text).map(PVal::Decimal);
        assert_eq!(written("1.50").unwrap().same(&d), Some(true));
        assert_eq!(written("1.50").unwrap().shown().as_deref(), Some("1.50"));
        assert_eq!(written("12").unwrap().shown().as_deref(), Some("12"));
        assert_eq!(written("12").unwrap().ordered(Order::Gt, &d), Some(true));
        assert_eq!(written("0.1234567891"), None);
        // One below 0 keeps its sign, in its text and in its place (D243).
        let below = written("-1.50").unwrap();
        assert_eq!(below.shown().as_deref(), Some("-1.50"));
        assert_eq!(below.ordered(Order::Lt, &decimal(0)), Some(true));
        assert_eq!(below.same(&written("-1.5").unwrap()), Some(true));
        assert_eq!(below.same(&d), Some(false));
        let PVal::Decimal(numeral) = &below else {
            panic!("a decimal")
        };
        assert_eq!(numeral.canonical(), "-1.5");
        let (s, t) = (PVal::Duration(1_500), PVal::Duration(90_000));
        assert_eq!(s.ordered(Order::Lt, &t), Some(true));
        assert_eq!(t.shown().as_deref(), Some("90000ms"));
        // Across kinds: no order, unequal.
        assert_eq!(PVal::Nat(1_500).ordered(Order::Lt, &t), None);
        assert_eq!(d.ordered(Order::Lt, &s), None);
        assert_eq!(PVal::Nat(1_500).same(&s), Some(false));
        assert_eq!(d.kind(), Some("Decimal"));
        assert_eq!(s.kind(), Some("Duration"));
        assert_eq!(PVal::Absent.kind(), None);
    }

    /// A whole number below 0 and a number with a fraction show their
    /// canonical text and stand among the others as the language orders
    /// numbers (records/console-design.md D243).
    #[test]
    fn numbers_below_0_and_with_a_fraction_stand_among_the_others() {
        let real = |x: f64| PVal::Number(Real::of(x).expect("a finite number"));
        let line = [
            PVal::Below(-3),
            PVal::Below(-1),
            real(-0.5),
            PVal::Nat(0),
            real(0.5),
            PVal::Nat(1),
            real(1.25),
            PVal::Nat(u64::MAX),
        ];
        for (i, a) in line.iter().enumerate() {
            for (j, b) in line.iter().enumerate() {
                assert_eq!(a.place(b), Some(i.cmp(&j)), "{a:?} {b:?}");
                assert_eq!(a.ordered(Order::Lt, b), Some(i < j), "{a:?} {b:?}");
                assert_eq!(a.same(b), Some(i == j), "{a:?} {b:?}");
            }
        }
        let texts: Vec<Option<String>> = line[1..6].iter().map(PVal::shown).collect();
        let texts: Vec<&str> = texts.iter().filter_map(Option::as_deref).collect();
        assert_eq!(texts, ["-1", "-0.5", "0", "0.5", "1"]);
        assert_eq!(real(1.0).shown().as_deref(), Some("1.0"));
        assert_eq!(real(1.0).same(&PVal::Nat(1)), Some(true));
        assert_eq!(Real::of(f64::NAN), None);
        // A decimal is no such number, and a text is none.
        let half = PVal::Decimal(Numeral::written("0.5").expect("a decimal"));
        assert_eq!(real(0.5).same(&half), Some(false));
        assert_eq!(real(0.5).ordered(Order::Lt, &half), None);
        assert_eq!(PVal::Below(-1).place(&PVal::text("-1")), None);
    }
}
