systems 2

/// Publish a local, finite preview without the application state, command inputs or handler source.
package entaxis-ui-screen-web;
use entaxis-ui-compose, entaxis-ui-document, html;

/// Refuse an incomplete graph or a target that cannot render the whole document.
fn screen_html(title: String, playback: entaxis-ui-compose::Playback) -> String {
    let screen = playback.screen;
    if playback.code != "" || screen == null || !document_supported(screen.tree)
        || len(playback.frames) == 0
        || !contains(range(len(playback.frames)), playback.first) {
        ""
    } else {
        let controls = from_entries(map(screen.sites, |s| [s.key, s.control]));
        let data = to_json(
            {controls: controls, playback: {first: playback.first, frames: playback.frames}},
        );
        SimulationPage(title, screen, data)
    }
}

/// The text that the component `SimulationPage` draws.
fn SimulationPage(title: String, screen: entaxis-ui-compose::Screen, data: String) -> String {
    "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><title>"
        + component_escaped(title)
        + "</title><link rel=\"stylesheet\" href=\"theme.css\"><script src=\"simulation.js\" defer></script></head><body><main"
        + component_attribute("data-preview", data)
        + ">"
        + DocumentNode(screen.tree)
        + "</main></body></html>"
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
