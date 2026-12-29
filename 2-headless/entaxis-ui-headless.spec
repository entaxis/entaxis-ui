systems 2

/// Read-only observations over permitted instance data. No browser or operation authority.
package entaxis-ui-headless;
use entaxis-ui;

/// One link as a reader encounters it.
struct ChapterObservation {
    instance: List<String>,
    role: String,
    name: String,
    content: List<String>,
    destination: entaxis-ui::UiRoute,
    available: Bool,
}

/// Keep the semantic route and words, dropping the web address.
fn eui_observe_chapter(tree: entaxis-ui::ChapterView) -> ChapterObservation {
    {
        instance: tree.instance,
        role: tree.role,
        name: tree.name,
        content: pluck(tree.content, "text"),
        destination: tree.destination,
        available: tree.available && eui_valid_chapter(tree),
    }
}

/// Describe the action without invoking it.
fn eui_observe_offer(tree: entaxis-ui::BorrowView) -> Map<String, String> {
    {
        role: "button",
        name: tree.label,
        action: tree.action,
        argument: tree.book,
        availability: tree.available,
        enabled: str(tree.enabled),
        status: tree.message,
        revision: str(tree.revision),
    }
}
