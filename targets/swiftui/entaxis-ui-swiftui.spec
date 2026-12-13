/// Generate the SwiftUI target as a Swift package. The application supplies routes and a session.
package entaxis-ui-swiftui;
use entaxis-ui, entaxis-ui-engine;

/// Reject unregistered destinations and unrecognized action signatures before emitting artifacts.
fn eui_swift_problem(card: entaxis-ui::ChapterView, registry: Map<String, String>) -> String {
    let a = eui_compile(eui_chapter_definition(), "swiftui/1");
    let b = eui_compile(eui_borrow_definition(), "swiftui/1");
    let dest = card.destination;
    if len(a.findings + b.findings) > 0 {
        "UI401"
    } else if !eui_valid_chapter(card) || trim(default(registry[dest.id], "")) == "" {
        "UI202"
    } else if eui_node(b.definition, "borrow").action != "borrow" {
        "UI301"
    } else {
        ""
    }
}

/// Only base64 is substituted into compiler input. Quotes, interpolation and markup stay data.
fn eui_swift_source(card: entaxis-ui::ChapterView, registry: Map<String, String>) -> String {
    let action = eui_borrow("state", "unknown", "", 0);
    let route = card.destination;
    let payload = {
        id: route.id,
        name: card.name,
        runs: card.content,
        detail: registry[route.id],
        book: action.book,
        label: action.label,
        action: action.action,
    };
    replace(
        eui_swift_template(),
        "__INPUT__",
        octets_text(octets(to_json(payload), "utf8"), "base64"),
    )
}

/// Build a complete native package or return no files for a configuration error.
fn eui_swift_files(card: entaxis-ui::ChapterView,
    registry: Map<String, String>) -> Map<String, String> {
    if eui_swift_problem(card, registry) != "" {
        {}
    } else {
        {
            "Package.swift": eui_swift_manifest(),
            "Sources/EntaxisUI/TutorialView.swift": eui_swift_source(card, registry),
            "Sources/EntaxisTutorial/EntaxisTutorialApp.swift": eui_swift_app(),
            "Tests/EntaxisUITests/TutorialTests.swift": eui_swift_tests(),
        }
    }
}
