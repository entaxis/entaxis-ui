systems 2

/// Link a project stylesheet into a rendered file map without interpreting its application.
package entaxis-ui-sheet;
use html;

/// Scope the first body opener. Preserve literal text inside scripts and reject a missing opener.
fn styled_page(name: String, document: String) -> String {
    let href = join_with(map(range(len(split(name, "/")) - 1), |i| "../"), "") + "entaxis.ui.css";
    let parts = split(document, "</head>");
    let head = parts[0];
    let body = split(default(first(slice(parts, 1, 2)), ""), "<body");
    if len(parts) != 2 || len(split(head, "<head>")) != 2 || contains(head, "<body")
        || contains(head, "href=\"" + href + "\"")
        || len(body) < 2
        || contains(parts[1], "data-entaxis-page=") {
        ""
    } else {
        head + ProjectLink(href) + "</head>" + body[0] + split(PageBody(name), ">")[0]
            + join_with(slice(body, 1, len(body)), "<body")
    }
}

/// Reject a collision with generated content or a malformed page before the file host creates any
/// output. Other assets remain in the file host.
fn styled_pages(files: Map<String, String>) -> Map<String, String>? {
    let changes = map(
        filter(entries(files), |e| endswith(e.key, ".html")),
        |e| [e.key, if type_of(e.value) == "string" { styled_page(e.key, e.value) } else { "" }],
    );
    if has(files, "entaxis.ui.css") || any(changes, |pair| pair[1] == "") {
        null
    } else {
        from_entries(changes)
    }
}

/// The text that the component `ProjectLink` draws.
fn ProjectLink(href: String) -> String {
    "<link rel=\"stylesheet\"" + component_own("href", href) + ">"
}

/// The text that the component `PageBody` draws.
fn PageBody(name: String) -> String {
    "<body" + component_attribute("data-entaxis-page", name) + "></body>"
}

/// The text a value has in a drawing: none for null, the items of a list joined, else its JSON.
fn component_text(value: Any) -> String {
    if value == null {
        ""
    } else if type_of(value) == "string" {
        str(value)
    } else if type_of(value) == "list" {
        join_with(
            map(
                value,
                |item| if item == null {
                    ""
                } else if type_of(item) == "string" {
                    str(item)
                } else {
                    to_json(item)
                },
            ),
            ", ",
        )
    } else {
        to_json(value)
    }
}

/// The text of a value with the characters of the markup as references.
fn component_escaped(value: Any) -> String {
    replace(replace(html(component_text(value)), "\"", "&quot;"), "'", "&#39;")
}

/// An attribute with the text of a value; none for null.
fn component_attribute(name: String, value: Any) -> String {
    if value == null { "" } else { " " + name + "=\"" + component_escaped(value) + "\"" }
}

/// An address as a browser reads its scheme: without a tab, a line break and the spaces around it.
fn component_read(address: String) -> String {
    lower(trim(regex_replace(address, r"[\t\n\r]", "")))
}

/// Whether an address, as a browser reads it, names no scheme.
fn component_relative(read: String) -> Bool {
    let scheme = split(read, ":")[0];
    scheme == read || regex_find(scheme, "[/?#]") != null
}

/// An attribute whose address is loaded or takes the data of a form; none for one of another site.
fn component_own(name: String, value: Any) -> String {
    let read = component_read(component_text(value));
    let plain = regex_find(read, r"[\x00-\x1f\x7f\\]") == null;
    if plain && component_relative(read) && !startswith(read, "//") {
        component_attribute(name, value)
    } else {
        ""
    }
}
