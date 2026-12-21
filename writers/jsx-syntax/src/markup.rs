//! The first pass over a template: tags, attributes, text and braces with
//! their byte ranges, before any rule of the slice. Only malformed markup is
//! refused here (`syntax`, class invalid); every well-formed construct is
//! kept for the slice's rules (crate::slice).

use crate::expr::close_brace;
use crate::{Class, Refusal, Span};

/// Templates nest at most this deep; a deeper one is refused, so no input
/// exhausts the stack.
pub(crate) const MAX_DEPTH: usize = 200;

#[derive(Debug)]
pub struct RawNode {
    /// The tag's name as written; empty for a fragment `<>`.
    pub name: String,
    pub name_span: Span,
    /// From `<` of the start tag to `>` of the end tag or of `/>`.
    pub span: Span,
    pub start_tag: Span,
    pub attrs: Vec<RawAttr>,
    pub body: RawBody,
}

#[derive(Debug)]
pub enum RawBody {
    SelfClosing,
    /// `span` runs from the end of the start tag to the start of the end
    /// tag.
    Content {
        span: Span,
        items: Vec<RawItem>,
    },
}

#[derive(Debug)]
pub enum RawItem {
    Text {
        span: Span,
    },
    /// `{...}`: `span` with the braces, `inner` without.
    Expr {
        span: Span,
        inner: Span,
    },
    Node(RawNode),
    /// `<!-- ... -->`.
    Comment {
        span: Span,
    },
}

#[derive(Debug)]
pub struct RawAttr {
    /// From the name, or `{` of a spread, to the end of the value.
    pub span: Span,
    pub kind: RawAttrKind,
}

#[derive(Debug)]
pub enum RawAttrKind {
    Named {
        name: String,
        name_span: Span,
        value: RawValue,
    },
    /// `{...}` in place of an attribute.
    Spread,
    /// `//` or `/* */` between attributes.
    Comment,
}

#[derive(Debug)]
pub enum RawValue {
    /// The name alone.
    None,
    /// `"..."` or `'...'`; `value` is the text between the quotes.
    Str { quote: u8, value: Span },
    /// `{...}`; `inner` is the text between the braces.
    Expr { inner: Span },
    /// An element as the value.
    Element,
    /// An unquoted literal (`n=12`).
    Bare,
}

pub(crate) fn syntax(start: usize, end: usize, detail: impl Into<String>) -> Refusal {
    Refusal::new(
        "syntax",
        Class::Invalid,
        format!("the construct is malformed: {}", detail.into()),
        start,
        end,
    )
}

fn space(b: u8) -> bool {
    matches!(b, b' ' | b'\t' | b'\r' | b'\n')
}

fn name_start(b: u8) -> bool {
    b.is_ascii_alphabetic() || b == b'_'
}

fn name_char(b: u8) -> bool {
    b.is_ascii_alphanumeric() || matches!(b, b'_' | b'.' | b':' | b'-')
}

pub(crate) struct Markup<'a> {
    src: &'a str,
    b: &'a [u8],
}

impl<'a> Markup<'a> {
    pub(crate) fn new(src: &'a str) -> Markup<'a> {
        Markup {
            src,
            b: src.as_bytes(),
        }
    }

    fn skip_space(&self, mut i: usize) -> usize {
        while i < self.b.len() && space(self.b[i]) {
            i += 1;
        }
        i
    }

    fn name_end(&self, mut i: usize) -> usize {
        while i < self.b.len() && name_char(self.b[i]) {
            i += 1;
        }
        i
    }

    fn braces(&self, open: usize) -> Result<usize, Refusal> {
        close_brace(self.src, open).ok_or_else(|| syntax(open, self.b.len(), "`{` is not closed"))
    }

    /// The item that starts with `<` at `at`, and the offset after it.
    pub(crate) fn item(&self, at: usize, depth: usize) -> Result<(RawItem, usize), Refusal> {
        if depth > MAX_DEPTH {
            return Err(syntax(
                at,
                at + 1,
                format!("tags nest deeper than {MAX_DEPTH} levels"),
            ));
        }
        let rest = &self.src[at..];
        if let Some(body) = rest.strip_prefix("<!--") {
            let end = body
                .find("-->")
                .map(|j| at + 4 + j + 3)
                .ok_or_else(|| syntax(at, self.b.len(), "a comment `<!--` is not closed"))?;
            return Ok((
                RawItem::Comment {
                    span: Span::new(at, end),
                },
                end,
            ));
        }
        if rest.starts_with("</") {
            let end = rest.find('>').map_or(self.b.len(), |j| at + j + 1);
            return Err(syntax(at, end, "a closing tag without its start tag"));
        }
        let (name, name_span, mut i) = if rest.starts_with("<>") {
            (String::new(), Span::new(at + 1, at + 1), at + 1)
        } else if self.b.get(at + 1).copied().is_some_and(name_start) {
            let end = self.name_end(at + 1);
            (
                self.src[at + 1..end].to_string(),
                Span::new(at + 1, end),
                end,
            )
        } else {
            return Err(syntax(at, at + 1, "`<` starts no tag"));
        };
        let mut attrs = Vec::new();
        loop {
            i = self.skip_space(i);
            let Some(&c) = self.b.get(i) else {
                return Err(syntax(
                    at,
                    self.b.len(),
                    format!("the start tag of <{name}> is not closed"),
                ));
            };
            match c {
                b'/' if self.b.get(i + 1) == Some(&b'>') => {
                    let end = i + 2;
                    let node = RawNode {
                        name,
                        name_span,
                        span: Span::new(at, end),
                        start_tag: Span::new(at, end),
                        attrs,
                        body: RawBody::SelfClosing,
                    };
                    return Ok((RawItem::Node(node), end));
                }
                b'/' if matches!(self.b.get(i + 1), Some(b'/' | b'*')) => {
                    let end = if self.b[i + 1] == b'/' {
                        self.src[i..].find('\n').map_or(self.b.len(), |j| i + j)
                    } else {
                        self.src[i + 2..]
                            .find("*/")
                            .map(|j| i + 2 + j + 2)
                            .ok_or_else(|| {
                                syntax(i, self.b.len(), "a comment `/*` is not closed")
                            })?
                    };
                    attrs.push(RawAttr {
                        span: Span::new(i, end),
                        kind: RawAttrKind::Comment,
                    });
                    i = end;
                }
                b'>' => {
                    i += 1;
                    break;
                }
                b'{' => {
                    let end = self.braces(i)?;
                    attrs.push(RawAttr {
                        span: Span::new(i, end),
                        kind: RawAttrKind::Spread,
                    });
                    i = end;
                }
                c if name_start(c) => {
                    let name_end = self.name_end(i);
                    let attr_name = self.src[i..name_end].to_string();
                    let mut j = self.skip_space(name_end);
                    let (value, end) = if self.b.get(j) == Some(&b'=') {
                        j = self.skip_space(j + 1);
                        self.value(j, depth)?
                    } else {
                        (RawValue::None, name_end)
                    };
                    attrs.push(RawAttr {
                        span: Span::new(i, end),
                        kind: RawAttrKind::Named {
                            name: attr_name,
                            name_span: Span::new(i, name_end),
                            value,
                        },
                    });
                    i = end;
                }
                _ => {
                    return Err(syntax(
                        i,
                        i + 1,
                        format!("an unexpected character in the start tag of <{name}>"),
                    ));
                }
            }
        }
        let start_tag = Span::new(at, i);
        let body_start = i;
        let mut items = Vec::new();
        loop {
            let Some(&c) = self.b.get(i) else {
                return Err(syntax(at, self.b.len(), format!("<{name}> is not closed")));
            };
            match c {
                b'<' if self.b.get(i + 1) == Some(&b'/') => {
                    let close_start = i;
                    let n_end = self.name_end(i + 2);
                    let close_name = &self.src[i + 2..n_end];
                    let gt = self.skip_space(n_end);
                    if self.b.get(gt) != Some(&b'>') {
                        return Err(syntax(
                            close_start,
                            gt.min(self.b.len()),
                            "a closing tag is not closed",
                        ));
                    }
                    let end = gt + 1;
                    if close_name != name {
                        return Err(syntax(
                            close_start,
                            end,
                            format!("`</{close_name}>` closes <{name}>"),
                        ));
                    }
                    let node = RawNode {
                        name,
                        name_span,
                        span: Span::new(at, end),
                        start_tag,
                        attrs,
                        body: RawBody::Content {
                            span: Span::new(body_start, close_start),
                            items,
                        },
                    };
                    return Ok((RawItem::Node(node), end));
                }
                _ => {
                    let (item, end) = self.child(i, depth + 1)?;
                    items.push(item);
                    i = end;
                }
            }
        }
    }

    /// The same grammar is used for the children of an element and
    /// the top-level siblings of a component template.
    fn child(&self, i: usize, depth: usize) -> Result<(RawItem, usize), Refusal> {
        match self.b[i] {
            b'<' => self.item(i, depth),
            b'{' => {
                let end = self.braces(i)?;
                Ok((
                    RawItem::Expr {
                        span: Span::new(i, end),
                        inner: Span::new(i + 1, end - 1),
                    },
                    end,
                ))
            }
            _ => {
                let len = self.src[i..].find(['<', '{']).unwrap_or(self.b.len() - i);
                let end = i + len;
                if let Some(j) = self.src[i..end].find(['}', '>']) {
                    let bad = self.src[i + j..].chars().next().unwrap_or('}');
                    return Err(syntax(
                        i + j,
                        i + j + 1,
                        format!("`{bad}` in text; JSX writes it as {{\"{bad}\"}}"),
                    ));
                }
                Ok((
                    RawItem::Text {
                        span: Span::new(i, end),
                    },
                    end,
                ))
            }
        }
    }

    pub(crate) fn siblings(&self, mut offset: usize) -> Result<Vec<RawItem>, Refusal> {
        let mut items = Vec::new();
        while offset < self.b.len() {
            let (item, end) = self.child(offset, 0)?;
            items.push(item);
            offset = end;
        }
        Ok(items)
    }

    /// The attribute value at `at`, and the offset after it.
    fn value(&self, at: usize, depth: usize) -> Result<(RawValue, usize), Refusal> {
        match self.b.get(at) {
            Some(&q @ (b'"' | b'\'')) => {
                let close = self.src[at + 1..]
                    .find(q as char)
                    .map(|j| at + 1 + j)
                    .ok_or_else(|| {
                        syntax(
                            at,
                            self.b.len(),
                            "an attribute's quoted value is not closed",
                        )
                    })?;
                Ok((
                    RawValue::Str {
                        quote: q,
                        value: Span::new(at + 1, close),
                    },
                    close + 1,
                ))
            }
            Some(b'{') => {
                let end = self.braces(at)?;
                Ok((
                    RawValue::Expr {
                        inner: Span::new(at + 1, end - 1),
                    },
                    end,
                ))
            }
            Some(b'<') => {
                let (_, end) = self.item(at, depth + 1)?;
                Ok((RawValue::Element, end))
            }
            Some(&c) if !space(c) && c != b'>' && c != b'/' => {
                let mut end = at;
                while end < self.b.len()
                    && !space(self.b[end])
                    && self.b[end] != b'>'
                    && !self.src[end..].starts_with("/>")
                {
                    end += 1;
                }
                Ok((RawValue::Bare, end))
            }
            _ => Err(syntax(at, at, "an attribute's `=` has no value")),
        }
    }
}
