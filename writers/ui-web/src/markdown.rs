//! Markdown documents from resources: read as UTF-8 text and rendered as
//! safe HTML for a page. The document names a `std::core::Resource` of
//! placement Product with `.md` or `.markdown` extension whose bytes the
//! writer's request carries.

use std::collections::BTreeMap;

use spec_protocol::BinaryFile;

use crate::Refusal;
use crate::images::shipped;
use crate::model::{Ir, Obj};

/// The largest markdown document the writer takes, in bytes.
pub const MAX_MARKDOWN: usize = 512 * 1024;

/// The markdown text of the resource `reference` that `where_` names, with
/// the path of the resource in the site.
#[allow(dead_code)]
pub(crate) fn read<'m, 'r>(
    ir: &Ir<'m>,
    reference: &str,
    resources: &'r [BinaryFile],
    where_: &Obj<'m, '_>,
) -> Result<(&'r str, &'m str), Refusal> {
    let shipped = shipped(ir, where_, reference, resources, "a markdown document")?;
    if shipped.ext != "md" && shipped.ext != "markdown" {
        return Err(where_.invalid(format!(
            "{} (`{}`) is no markdown document: a file of extension `.md` or `.markdown`",
            shipped.what, shipped.path
        )));
    }
    if shipped.bytes.len() > MAX_MARKDOWN {
        return Err(where_.invalid(format!(
            "{} (`{}`) is {} bytes, above the {MAX_MARKDOWN} bytes of a markdown document",
            shipped.what,
            shipped.path,
            shipped.bytes.len()
        )));
    }
    let text = std::str::from_utf8(shipped.bytes).map_err(|_| {
        where_.invalid(format!(
            "{} (`{}`) is no UTF-8 text",
            shipped.what, shipped.path
        ))
    })?;
    Ok((text, shipped.path))
}

/// Escape the characters that carry meaning in HTML text and attributes.
fn escape_html(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    for ch in text.chars() {
        match ch {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '"' => out.push_str("&quot;"),
            '\'' => out.push_str("&#39;"),
            _ => out.push(ch),
        }
    }
    out
}

/// A URL the page may carry: `https://`, `http://`, `mailto:`, an anchor
/// `#`, or a relative path with no `:` before its first `/`.
fn safe_url(url: &str) -> Option<&str> {
    let url = url.trim();
    if url.is_empty() {
        return None;
    }
    let lower = url.to_ascii_lowercase();
    if lower.starts_with("https://")
        || lower.starts_with("http://")
        || lower.starts_with("mailto:")
        || url.starts_with('#')
    {
        return Some(url);
    }
    let head = url.split('/').next().unwrap_or(url);
    if head.contains(':') {
        return None;
    }
    Some(url)
}

/// The lowercase ASCII hyphenated slug of `text`, `section` when empty.
fn slug(text: &str) -> String {
    let mut out = String::new();
    let mut pending = false;
    for ch in text.chars() {
        if ch.is_ascii_alphanumeric() {
            if pending && !out.is_empty() {
                out.push('-');
            }
            pending = false;
            out.push(ch.to_ascii_lowercase());
        } else {
            pending = true;
        }
    }
    if out.is_empty() {
        out.push_str("section");
    }
    out
}

/// `(label, target, rest)` of `label](target)rest`. The `target` may hold
/// balanced parentheses, as in `Rust_(programming_language)`.
fn take_link(text: &str) -> Option<(&str, &str, &str)> {
    let mid = text.find("](")?;
    let label = &text[..mid];
    let after = &text[mid + 2..];
    let mut depth = 0usize;
    let mut end = None;
    for (i, ch) in after.char_indices() {
        match ch {
            '(' => depth += 1,
            ')' if depth == 0 => {
                end = Some(i);
                break;
            }
            ')' => depth -= 1,
            _ => {}
        }
    }
    let end = end?;
    Some((label, &after[..end], &after[end + 1..]))
}

/// The inline HTML of `text`: code spans, strong, emphasis, images and links.
fn render_inline(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    let mut rest = text;
    while let Some(ch) = rest.chars().next() {
        if ch == '`' {
            if let Some(end) = rest[1..].find('`') {
                out.push_str("<code>");
                out.push_str(&escape_html(&rest[1..1 + end]));
                out.push_str("</code>");
                rest = &rest[2 + end..];
                continue;
            }
        } else if rest.starts_with("![") {
            if let Some((alt, src, tail)) = take_link(&rest[2..]) {
                if let Some(url) = safe_url(src) {
                    out.push_str("<img src=\"");
                    out.push_str(&escape_html(url));
                    out.push_str("\" alt=\"");
                    out.push_str(&escape_html(alt));
                    out.push_str("\">");
                } else {
                    out.push_str(&escape_html(alt));
                }
                rest = tail;
                continue;
            }
        } else if rest.starts_with('[') {
            if let Some((label, href, tail)) = take_link(&rest[1..]) {
                if let Some(url) = safe_url(href) {
                    out.push_str("<a href=\"");
                    out.push_str(&escape_html(url));
                    out.push_str("\">");
                    out.push_str(&render_inline(label));
                    out.push_str("</a>");
                } else {
                    out.push_str(&render_inline(label));
                }
                rest = tail;
                continue;
            }
        } else if rest.starts_with("**") {
            if let Some(end) = rest[2..].find("**") {
                out.push_str("<strong>");
                out.push_str(&render_inline(&rest[2..2 + end]));
                out.push_str("</strong>");
                rest = &rest[4 + end..];
                continue;
            }
        } else if ch == '*'
            && let Some(end) = rest[1..].find('*')
        {
            out.push_str("<em>");
            out.push_str(&render_inline(&rest[1..1 + end]));
            out.push_str("</em>");
            rest = &rest[2 + end..];
            continue;
        }
        out.push_str(&escape_html(ch.encode_utf8(&mut [0u8; 4])));
        rest = &rest[ch.len_utf8()..];
    }
    out
}

fn is_hr(line: &str) -> bool {
    let t: String = line.chars().filter(|c| !c.is_whitespace()).collect();
    t.len() >= 3 && (t.chars().all(|c| c == '-') || t.chars().all(|c| c == '*'))
}

fn list_item(line: &str) -> Option<(bool, &str)> {
    let t = line.trim_start();
    if let Some(rest) = t.strip_prefix("- ").or_else(|| t.strip_prefix("* ")) {
        return Some((false, rest));
    }
    let digits = t.chars().take_while(|c| c.is_ascii_digit()).count();
    if digits > 0 && t[digits..].starts_with(". ") {
        return Some((true, &t[digits + 2..]));
    }
    None
}

fn table_cells(line: &str) -> Vec<&str> {
    let t = line.trim();
    let t = t.strip_prefix('|').unwrap_or(t);
    let t = t.strip_suffix('|').unwrap_or(t);
    t.split('|').map(|c| c.trim()).collect()
}

fn is_table_sep(line: &str) -> bool {
    let cells = table_cells(line);
    !cells.is_empty()
        && cells.iter().all(|c| {
            let c = c.trim_matches(':');
            !c.is_empty() && c.chars().all(|ch| ch == '-')
        })
}

fn starts_block(lines: &[&str], i: usize) -> bool {
    let t = lines[i].trim();
    t.starts_with("```")
        || t.starts_with('#')
        || t.starts_with('>')
        || is_hr(t)
        || list_item(t).is_some()
        || (t.contains('|') && i + 1 < lines.len() && is_table_sep(lines[i + 1]))
}

/// The rendered HTML of a markdown document.
pub fn render_html(markdown: &str) -> String {
    let mut out = String::from("<div class=\"ui-markdown\">\n");
    let mut used = BTreeMap::new();
    render_blocks(markdown, &mut out, &mut used);
    out.push_str("</div>");
    out
}

fn render_blocks(markdown: &str, out: &mut String, used: &mut BTreeMap<String, usize>) {
    let lines: Vec<&str> = markdown.lines().collect();
    let mut i = 0;
    while i < lines.len() {
        let line = lines[i];
        let t = line.trim();
        if t.is_empty() {
            i += 1;
            continue;
        }
        if let Some(rest) = t.strip_prefix("```") {
            let lang = rest.trim();
            i += 1;
            let mut code = String::new();
            while i < lines.len() && !lines[i].trim().starts_with("```") {
                code.push_str(lines[i]);
                code.push('\n');
                i += 1;
            }
            if i < lines.len() {
                i += 1;
            }
            out.push_str("<div class=\"ui-md-pre\"><pre><code");
            if !lang.is_empty() {
                out.push_str(" class=\"language-");
                out.push_str(&escape_html(lang.split_whitespace().next().unwrap_or("")));
                out.push('"');
            }
            out.push('>');
            out.push_str(&escape_html(&code));
            out.push_str("</code></pre></div>\n");
            continue;
        }
        let hashes = line.chars().take_while(|c| *c == '#').count();
        if (1..=6).contains(&hashes) && line[hashes..].starts_with(' ') {
            let text = line[hashes..].trim();
            let base = slug(text);
            let n = used.entry(base.clone()).or_insert(0);
            let id = if *n == 0 {
                base
            } else {
                format!("{base}-{}", *n)
            };
            *n += 1;
            out.push_str(&format!(
                "<h{hashes} id=\"{}\">{}</h{hashes}>\n",
                escape_html(&id),
                render_inline(text)
            ));
            i += 1;
            continue;
        }
        if is_hr(t) {
            out.push_str("<hr>\n");
            i += 1;
            continue;
        }
        if t.starts_with('>') {
            let mut inner = Vec::new();
            while i < lines.len() {
                if let Some(rest) = lines[i].trim().strip_prefix('>') {
                    inner.push(rest.strip_prefix(' ').unwrap_or(rest));
                    i += 1;
                } else {
                    break;
                }
            }
            out.push_str("<blockquote>\n");
            render_blocks(&inner.join("\n"), out, used);
            out.push_str("</blockquote>\n");
            continue;
        }
        if let Some((ordered, _)) = list_item(line) {
            let tag = if ordered { "ol" } else { "ul" };
            out.push_str(&format!("<{tag}>\n"));
            while i < lines.len() {
                match list_item(lines[i]) {
                    Some((o, text)) if o == ordered => {
                        out.push_str("<li>");
                        out.push_str(&render_inline(text));
                        out.push_str("</li>\n");
                        i += 1;
                    }
                    _ => break,
                }
            }
            out.push_str(&format!("</{tag}>\n"));
            continue;
        }
        if t.contains('|') && i + 1 < lines.len() && is_table_sep(lines[i + 1]) {
            let head = table_cells(lines[i]);
            i += 2;
            out.push_str("<div class=\"ui-md-table\"><table><thead><tr>");
            for cell in head {
                out.push_str("<th>");
                out.push_str(&render_inline(cell));
                out.push_str("</th>");
            }
            out.push_str("</tr></thead><tbody>");
            while i < lines.len() && !lines[i].trim().is_empty() && lines[i].contains('|') {
                out.push_str("<tr>");
                for cell in table_cells(lines[i]) {
                    out.push_str("<td>");
                    out.push_str(&render_inline(cell));
                    out.push_str("</td>");
                }
                out.push_str("</tr>");
                i += 1;
            }
            out.push_str("</tbody></table></div>\n");
            continue;
        }
        let start = i;
        i += 1;
        while i < lines.len() && !lines[i].trim().is_empty() && !starts_block(&lines, i) {
            i += 1;
        }
        let para = lines[start..i]
            .iter()
            .map(|l| l.trim())
            .collect::<Vec<_>>()
            .join(" ");
        out.push_str("<p>");
        out.push_str(&render_inline(&para));
        out.push_str("</p>\n");
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn headings_have_unique_slugs() {
        let html = render_html("# Hello, World!\n\n## Hello, World!\n\n### Héllo");
        assert!(html.contains("<h1 id=\"hello-world\">Hello, World!</h1>"));
        assert!(html.contains("<h2 id=\"hello-world-1\">Hello, World!</h2>"));
        assert!(html.contains("<h3 id=\"h-llo\">Héllo</h3>"));
        assert!(html.contains("<div class=\"ui-markdown\">"));
    }

    #[test]
    fn inline_formatting() {
        let html = render_html("**bold** *em* `x < y`");
        assert!(html.contains("<strong>bold</strong>"));
        assert!(html.contains("<em>em</em>"));
        assert!(html.contains("<code>x &lt; y</code>"));
        let html = render_html("[site](https://example.com) ![pic](img/a.png)");
        assert!(html.contains("<a href=\"https://example.com\">site</a>"));
        assert!(html.contains("<img src=\"img/a.png\" alt=\"pic\">"));
    }

    #[test]
    fn fenced_code_blocks() {
        let html = render_html("```rust\nfn x() { < 1 }\n```\n");
        assert!(html.contains(
            "<div class=\"ui-md-pre\"><pre><code class=\"language-rust\">fn x() { &lt; 1 }\n</code></pre></div>"
        ));
    }

    #[test]
    fn lists_and_quotes_and_hr() {
        let html = render_html("- one\n- two\n\n1. first\n2. second");
        assert!(html.contains("<ul>\n<li>one</li>\n<li>two</li>\n</ul>"));
        assert!(html.contains("<ol>\n<li>first</li>\n<li>second</li>\n</ol>"));
        let html = render_html("> quoted\n> more");
        assert!(html.contains("<blockquote>\n<p>quoted more</p>\n</blockquote>"));
        let html = render_html("---\n\n***");
        assert_eq!(html.matches("<hr>").count(), 2);
    }

    #[test]
    fn pipe_tables() {
        let html = render_html("| A | B |\n| --- | :-: |\n| 1 | 2 |\n");
        assert!(html.contains("<div class=\"ui-md-table\"><table><thead><tr>"));
        assert!(html.contains("<th>A</th><th>B</th>"));
        assert!(html.contains("<tbody><tr><td>1</td><td>2</td></tr></tbody>"));
        assert!(html.contains("</table></div>"));
    }

    #[test]
    fn escapes_html_and_neutralizes_bad_urls() {
        let html = render_html(
            "<script>alert(1)</script>\n\n[x](javascript:alert(1)) ![y](data:text/html,boom)",
        );
        assert!(html.contains("&lt;script&gt;alert(1)&lt;/script&gt;"));
        assert!(!html.contains("<script>"));
        assert!(!html.contains("javascript:"));
        assert!(!html.contains("data:"));
        assert!(html.contains("<p>x y</p>"));
    }
}
