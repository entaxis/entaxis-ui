// entaxis-ui-sheet.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-sheet;
use html;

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
