/// Link a project stylesheet into a rendered file map without interpreting its application.
package entaxis-ui-sheet;
use html;

/// Scope the first body opener. Preserve literal text inside scripts and reject a missing opener.
fn styled_page(name: String, document: String) -> String {
    let href = join_with(map(range(len(split(name, "/")) - 1), |i| "../"), "") + "entaxis.ui.css";
    let parts = split(document, "</head>");
    let head = parts[0];
    let body = split(default(parts[1], ""), "<body");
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

/// One external link after all of the site's own stylesheets.
component ProjectLink(href: String) {
    <link rel="stylesheet" href={href} />
}

/// Let the HTML printer escape the page name in attribute context.
component PageBody(name: String) {
    <body data-entaxis-page={name} />
}

/// Read the renderer's JSON once. Return only changed pages. No application package or stylesheet
/// contents enter this world.
query link {
    input
    | select styled_pages(it)
    | where it != null
    | select to_json(it)
}
