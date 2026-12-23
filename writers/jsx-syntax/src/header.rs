//! The field block of a `.jsx` component file (corpus row 68): a YAML
//! mapping between two `---` lines. The slice reads the keys `summary` (a
//! plain one-line scalar, kept as a comment) and `args` (one `name: Type`
//! per indented line, a Text parameter optionally with its default
//! `name: Text = "text"` (records/console-design.md D80), and the slot
//! `children: html` of row 62), both as plain one-line scalars; a default
//! is a text in double quotes, which holds any character a literal
//! attribute's text holds (records/console-design.md D84). Both keys
//! are optional: a block without `args` is a component without parameters
//! (row 72). Every other key is refused; `let` as a local binding spec 0.1
//! lacks (row 71).

use crate::markup::syntax;
use crate::{
    Args, Class, Parameter, ParameterDefault, Refusal, Slot, Span, Summary, placeholder_problem,
};

/// The field block read: its parts, the offset where the template starts,
/// and the refusals of its entries.
pub(crate) struct Header {
    pub summary: Option<Summary>,
    pub args: Option<Args>,
    pub template: usize,
}

struct Line {
    /// Content without the line feed and a carriage return before it.
    start: usize,
    end: usize,
}

fn lines(src: &str) -> Vec<Line> {
    let mut out = Vec::new();
    let mut start = 0;
    for (i, c) in src.char_indices() {
        if c == '\n' {
            let end = if i > start && src.as_bytes()[i - 1] == b'\r' {
                i - 1
            } else {
                i
            };
            out.push(Line { start, end });
            start = i + 1;
        }
    }
    if start < src.len() {
        out.push(Line {
            start,
            end: src.len(),
        });
    }
    out
}

/// The offset after the line feed that ends the line at `end`, or the end
/// of `src`.
fn after_line(src: &str, end: usize) -> usize {
    src[end..].find('\n').map_or(src.len(), |j| end + j + 1)
}

fn is_ident(s: &str) -> bool {
    let mut chars = s.chars();
    chars
        .next()
        .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
        && chars.all(|c| c.is_ascii_alphanumeric() || c == '_')
}

fn is_key(s: &str) -> bool {
    let mut chars = s.chars();
    chars
        .next()
        .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
        && chars.all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '-')
}

/// Whether `v` is a YAML plain scalar of one line that holds no other YAML
/// syntax: no quote, flow or block indicator, anchor, tag or comment.
pub(crate) fn plain(v: &str) -> bool {
    !v.is_empty()
        && !v.starts_with([
            '\'', '"', '[', ']', '{', '}', '>', '|', '*', '&', '!', '%', '@', '#', '`',
        ])
        && !v.starts_with("- ")
        && v != "-"
        && !v.contains(": ")
        && !v.ends_with(':')
        && !v.contains(" #")
}

fn form(start: usize, end: usize) -> Refusal {
    Refusal::new(
        "field-block:form",
        Class::Unsupported,
        "not in the slice: the slice reads plain one-line scalars",
        start,
        end,
    )
}

struct Entry {
    key: String,
    span: Span,
    /// The inline value and its range.
    value: Option<(usize, usize)>,
    /// The indented lines of a block value.
    nested: Vec<Line>,
}

pub(crate) fn sections(src: &str) -> Result<(Span, usize), Refusal> {
    let all = lines(src);
    let close = closing_line(src, &all)?;
    Ok((
        Span::new(after_line(src, all[0].end), all[close].start),
        after_line(src, all[close].end),
    ))
}

fn closing_line(src: &str, all: &[Line]) -> Result<usize, Refusal> {
    let opens = all.first().is_some_and(|l| &src[l.start..l.end] == "---");
    if !opens {
        let end = all.first().map_or(0, |l| l.end);
        return Err(Refusal::new(
            "declaration",
            Class::Unsupported,
            "not in the slice: a component file starts with its field block `---`",
            0,
            end,
        ));
    }
    let Some(close) = all
        .iter()
        .skip(1)
        .position(|l| &src[l.start..l.end] == "---")
    else {
        return Err(syntax(
            0,
            src.len(),
            "the field block is not closed by `---`",
        ));
    };
    Ok(close + 1)
}

/// The field block of `src`, or the refusal that ends reading it; the
/// refusals of single entries go to `refusals`.
pub(crate) fn read(src: &str, refusals: &mut Vec<Refusal>) -> Result<Header, Refusal> {
    let all = lines(src);
    let close = closing_line(src, &all)?;
    let block = &all[1..close];
    let template = after_line(src, all[close].end);

    let mut entries: Vec<Entry> = Vec::new();
    for line in block {
        let text = &src[line.start..line.end];
        if text.trim().is_empty() {
            continue;
        }
        let indent = text.len() - text.trim_start_matches([' ', '\t']).len();
        let content_start = line.start + indent;
        if text[..indent].contains('\t') {
            return Err(syntax(
                line.start,
                line.end,
                "a tab indents a field-block line",
            ));
        }
        if text[indent..].starts_with('#') {
            refusals.push(Refusal::new(
                "comment",
                Class::Unsupported,
                "not in the slice",
                content_start,
                line.end,
            ));
            continue;
        }
        if indent > 0 {
            let Some(entry) = entries.last_mut() else {
                return Err(syntax(
                    content_start,
                    line.end,
                    "an indented line belongs to no key",
                ));
            };
            entry.span = Span::new(entry.span.start as usize, line.end);
            entry.nested.push(Line {
                start: content_start,
                end: line.end,
            });
            continue;
        }
        let Some(colon) = text.find(':') else {
            return Err(syntax(
                line.start,
                line.end,
                "a field-block line is no `key: value`",
            ));
        };
        let key = &text[..colon];
        let after = &text[colon + 1..];
        if !is_key(key) || !(after.is_empty() || after.starts_with(' ')) {
            return Err(syntax(
                line.start,
                line.end,
                "a field-block line is no `key: value`",
            ));
        }
        if entries.iter().any(|e| e.key == key) {
            return Err(syntax(
                line.start,
                line.start + colon,
                format!("the key `{key}` occurs twice"),
            ));
        }
        let value = (!after.trim().is_empty()).then(|| {
            let lead = after.len() - after.trim_start().len();
            let start = line.start + colon + 1 + lead;
            (start, line.start + colon + 1 + after.trim_end().len())
        });
        entries.push(Entry {
            key: key.to_string(),
            span: Span::new(line.start, line.end),
            value,
            nested: Vec::new(),
        });
    }

    let mut summary = None;
    let mut args = None;
    for entry in entries {
        let (start, end) = (entry.span.start as usize, entry.span.end as usize);
        match entry.key.as_str() {
            "summary" => match entry.value {
                Some((vs, ve)) if entry.nested.is_empty() && plain(&src[vs..ve]) => {
                    summary = Some(Summary {
                        span: entry.span,
                        text: src[vs..ve].to_string(),
                        text_span: Span::new(vs, ve),
                    });
                }
                _ => refusals.push(form(start, end)),
            },
            "args" => {
                if entry.value.is_some() {
                    refusals.push(form(start, end));
                    continue;
                }
                let (parameters, children) = parameters(src, &entry.nested, refusals)?;
                args = Some(Args {
                    span: entry.span,
                    parameters,
                    children,
                });
            }
            "let" => refusals.push(Refusal::new(
                "expression:inexpressible",
                Class::Inexpressible,
                "spec 0.1 has no local binding (docs/grammar.md)",
                start,
                end,
            )),
            key => refusals.push(Refusal::new(
                format!("field-block:{key}"),
                Class::Unsupported,
                "not in the slice",
                start,
                end,
            )),
        }
    }
    Ok(Header {
        summary,
        args,
        template,
    })
}

fn slot(reason: &str, start: usize, end: usize) -> Refusal {
    Refusal::new(
        "composition",
        Class::Unsupported,
        format!("not in the slice: {reason}"),
        start,
        end,
    )
}

/// The parameters of `args` and its slot `children: html`.
fn parameters(
    src: &str,
    nested: &[Line],
    refusals: &mut Vec<Refusal>,
) -> Result<(Vec<Parameter>, Option<Slot>), Refusal> {
    let mut out: Vec<Parameter> = Vec::new();
    let mut children: Option<Slot> = None;
    let indent = nested.first().map(|l| l.start - line_start(src, l.start));
    for line in nested {
        let text = &src[line.start..line.end];
        if Some(line.start - line_start(src, line.start)) != indent {
            refusals.push(form(line.start, line.end));
            continue;
        }
        let Some(colon) = text.find(':') else {
            refusals.push(form(line.start, line.end));
            continue;
        };
        let name = &text[..colon];
        let after = &text[colon + 1..];
        let value = after.trim();
        // The type is a plain scalar; the default after it is a text in
        // double quotes, which holds any character a literal attribute
        // holds, `: ` and ` #` too (records/console-design.md D84).
        let written_type = value.split_once(" = ").map_or(value, |(ty, _)| ty);
        if !after.starts_with(' ') || !plain(written_type) {
            refusals.push(form(line.start, line.end));
            continue;
        }
        if !is_ident(name) {
            return Err(syntax(
                line.start,
                line.start + colon,
                format!("`{name}` is no parameter name"),
            ));
        }
        if out.iter().any(|p| p.name == name) || (name == "children" && children.is_some()) {
            return Err(syntax(
                line.start,
                line.start + colon,
                format!("the parameter `{name}` occurs twice"),
            ));
        }
        let type_start = line.start + colon + 1 + (after.len() - after.trim_start().len());
        let type_end = type_start + value.len();
        match (name == "children", value == "html") {
            (true, true) => {
                children = Some(Slot {
                    span: Span::new(line.start, type_end),
                    name: name.to_string(),
                    name_span: Span::new(line.start, line.start + colon),
                    type_span: Span::new(type_start, type_end),
                });
                continue;
            }
            (true, false) => {
                refusals.push(slot(
                    "`children` is the slot `children: html`",
                    line.start,
                    type_end,
                ));
                continue;
            }
            (false, true) => {
                refusals.push(slot("a slot other than `children`", line.start, type_end));
                continue;
            }
            (false, false) => {}
        }
        // `name: Text = "text"`: the text a call that gives no argument
        // binds (records/console-design.md D80).
        let (value_type, default) = match value.split_once(" = ") {
            None => (value, None),
            Some((ty, quoted)) => match default_of(src, ty, quoted, type_start + ty.len() + 3) {
                Ok(d) => (ty, Some(d)),
                Err(reason) => {
                    refusals.push(Refusal::new(
                        "field-block:default",
                        Class::Unsupported,
                        format!("not in the slice: {reason}"),
                        line.start,
                        type_end,
                    ));
                    continue;
                }
            },
        };
        out.push(Parameter {
            span: Span::new(line.start, type_end),
            name: name.to_string(),
            name_span: Span::new(line.start, line.start + colon),
            value_type: value_type.to_string(),
            type_span: Span::new(type_start, type_start + value_type.len()),
            default,
        });
    }
    Ok((out, children))
}

/// The default `quoted`, which starts at `at`, of a parameter of type `ty`:
/// a text in double quotes, of a Text parameter or of a Value parameter,
/// which takes it as a text (records/console-design.md D141), as a literal
/// attribute is written (no empty text, no entity), whose braces are the
/// placeholders of a message, `{name}` (D83).
fn default_of(
    src: &str,
    ty: &str,
    quoted: &str,
    at: usize,
) -> Result<ParameterDefault, &'static str> {
    if ty != "Text" && ty != "Value" {
        return Err(
            "a default of a parameter that is neither a Text nor a Value; only a Text or a Value \
             parameter takes one",
        );
    }
    let inner = quoted
        .strip_prefix('"')
        .and_then(|q| q.strip_suffix('"'))
        .filter(|i| !i.contains('"'))
        .ok_or("a default is a text in double quotes: `name: Text = \"text\"`")?;
    if inner.is_empty() {
        return Err("an empty default");
    }
    if placeholder_problem(inner).is_some() {
        return Err("braces in a default outside the placeholders of a message, `{name}`");
    }
    if inner.contains('&') {
        return Err("an entity in a default");
    }
    let span = Span::new(at + 1, at + 1 + inner.len());
    debug_assert_eq!(span.text(src), inner);
    Ok(ParameterDefault {
        text: inner.to_string(),
        span,
    })
}

fn line_start(src: &str, at: usize) -> usize {
    src[..at].rfind('\n').map_or(0, |j| j + 1)
}
