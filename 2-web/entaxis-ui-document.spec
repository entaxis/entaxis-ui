systems 2

/// The static HTML target for pages composed from text, links and layout primitives.
package entaxis-ui-document;
use entaxis-ui, entaxis-ui-code-web, html;

/// A document cannot silently drop a host control or an unrecognised text role.
fn document_supported(root: entaxis-ui::PageNode) -> Bool {
    let walk = page_walk(root);
    let nodes = walk.nodes;
    let ids = pluck(nodes, "id");
    len(walk.frontier) == 0 && len(set(ids)) == len(ids) && valid_form_controls(nodes)
        && all(
            nodes,
            |n| {
                let role = default(n.role, "group");
                if has(n, "control") {
                    true
                } else if n.kind == "Text" {
                    contains(
                        ["heading", "subheading", "title", "paragraph", "code"],
                        default(n.role, "paragraph"),
                    )
                } else if n.kind == "Link" {
                    len(default(n.children, [])) == 0
                        && (n.href == "index.html"
                            || startswith(n.href, "#")
                                && contains(ids, slice(n.href, 1, len(n.href))))
                } else {
                    contains(["Row", "Column", "Grid"], n.kind) && role == "group"
                }
            },
        )
}

/// The text that the component `DocumentNode` draws.
fn DocumentNode(n: entaxis-ui::PageNode) -> String {
    let kind = n.kind;
    let skin = default(n.style, null);
    let role = default(n.role, "paragraph");
    let control = default(n.control, "");
    (if form_control(n) { FormControl(n) } else { "" })
        + (if control == "Dialog" { DocumentDialog(n, false) } else { "" })
        + (if control == "Choice" {
            "<label"
                + component_attribute("for", n.id)
                + ">"
                + component_escaped(n.label)
                + "</label><select"
                + component_attribute("id", n.id)
                + " disabled"
                + component_attribute("class", skin)
                + ">"
                + join_with(
                    map(
                        default(n.children, []),
                        |option| "<option"
                            + component_attribute("id", option.id)
                            + component_attribute("value", option.id)
                            + ">"
                            + component_escaped(option.text)
                            + "</option>",
                    ),
                    "",
                )
                + "</select>"
        } else {
            ""
        })
        + (if control == "Collection" {
            "<ul"
                + component_attribute("id", n.id)
                + component_attribute("aria-label", n.label)
                + component_attribute("class", skin)
                + ">"
                + join_with(
                    map(default(n.children, []), |child| "<li>" + DocumentNode(child) + "</li>"),
                    "",
                )
                + "</ul>"
        } else {
            ""
        })
        + (if control == "Tabs" { TabStrip(n, true) } else { "" })
        + (if kind == "Text" && control == "" {
            (if role == "heading" {
                    "<h1"
                        + component_attribute("id", n.id)
                        + component_attribute("class", skin)
                        + ">"
                        + component_escaped(n.text)
                        + "</h1>"
                } else {
                    ""
                })
                + (if role == "subheading" || role == "title" {
                    "<h2"
                        + component_attribute("id", n.id)
                        + component_attribute("class", skin)
                        + ">"
                        + component_escaped(n.text)
                        + "</h2>"
                } else {
                    ""
                })
                + (if role == "code" {
                    CodeBlock(n.id, default(n.label, "Source"), default(n.style, "Entaxis"), n.text)
                } else {
                    ""
                })
                + (if role == "paragraph" {
                    "<p"
                        + component_attribute("id", n.id)
                        + component_attribute("class", skin)
                        + ">"
                        + component_escaped(n.text)
                        + "</p>"
                } else {
                    ""
                })
        } else {
            ""
        })
        + (if kind == "Link" {
            "<a"
                + component_attribute("id", n.id)
                + component_attribute("class", skin)
                + component_address("href", n.href, false)
                + ">"
                + component_escaped(n.text)
                + "</a>"
        } else {
            ""
        })
        + (if (kind == "Column" || kind == "Row" || kind == "Grid") && control == "" {
            "<div"
                + component_attribute("id", n.id)
                + component_attribute("class", kind + " " + default(n.style, ""))
                + ">"
                + join_with(map(default(n.children, []), |child| DocumentNode(child)), "")
                + "</div>"
        } else {
            ""
        })
}

/// The text that the component `DocumentPage` draws.
fn DocumentPage(title: String, root: entaxis-ui::PageNode) -> String {
    "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><title>"
        + component_escaped(title)
        + "</title><link rel=\"stylesheet\" href=\"theme.css\"></head><body><main>"
        + DocumentNode(root)
        + "</main></body></html>"
}

/// The text that the component `DocumentDialog` draws.
fn DocumentDialog(n: entaxis-ui::PageNode, open: Bool) -> String {
    "<dialog"
        + component_attribute("id", n.id)
        + component_attribute("aria-label", n.label)
        + component_attribute("class", n.style)
        + component_flag("open", open)
        + ">"
        + join_with(map(default(n.children, []), |child| DocumentNode(child)), "")
        + "</dialog>"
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

/// An attribute that stands by its name when the value is true.
fn component_flag(name: String, value: Any) -> String {
    if value == true || value == "true" { " " + name } else { "" }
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

/// Whether an address runs nothing: a relative one, one with a scheme named here, and a picture as
/// data where `picture` allows it. An address with a control character that a browser keeps is
/// refused.
fn component_reaches(address: String, picture: Bool) -> Bool {
    let read = component_read(address);
    let relative = component_relative(read);
    let named = contains(["http", "https", "mailto", "tel"], split(read, ":")[0]);
    let shown = picture && startswith(read, "data:image/");
    regex_find(read, r"[\x00-\x1f\x7f]") == null && (relative || named || shown)
}

/// An attribute that holds an address; none for one that can run something.
fn component_address(name: String, value: Any, picture: Bool) -> String {
    let safe = component_reaches(component_text(value), picture);
    if safe { component_attribute(name, value) } else { "" }
}
