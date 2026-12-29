// entaxis-ui.spec: pure typed chapter and borrow projections (no reflection built-ins).

package entaxis-ui;

/// Project the checked chapter definition with its typed input. The site validates the supplied
/// href against its page table before accepting a build.
fn eui_chapter(id: String, number: String, title: String, lead: String, minutes: String,
    href: String) -> ChapterView {
    let d = eui_chapter_definition();
    let link = eui_node(d, d.root);
    let col = eui_node(d, link.children[0]);
    let c = {id: id, number: number, title: title, lead: lead, minutes: minutes};
    let key = if link.argument == "c.id" { id } else { "" };
    let name = if link.label == "c.title" { title } else { "" };
    let valid = trim(name) != "" && key != "" && matches_regex(href, "^[a-zA-Z0-9_-]+[.]html$");
    {
        instance: ["chapters", key, link.id],
        role: lower(link.kind),
        name: name,
        content: map(col.children, |ref| eui_chapter_run(eui_node(d, ref), c)),
        destination: {route: link.route, id: key},
        href: if valid { href } else { "" },
        available: valid,
    }
}

/// Resolve one text field from the chapter snapshot.
fn eui_chapter_run(node: UiNode, c: Map<String, String>) -> UiRun {
    {
        id: node.id,
        role: node.role,
        text: if node.text == "c.id" {
            c["id"]
        } else if node.text == "c.number" {
            c["number"]
        } else if node.text == "c.title" {
            c["title"]
        } else if node.text == "c.lead" {
            c["lead"]
        } else if node.text == "c.minutes" {
            c["minutes"]
        } else {
            ""
        },
    }
}

/// A host-supplied public offer. The action is still subject to the host's decision.
fn eui_borrow(book: String, available: String, message: String, revision: Int) -> BorrowView {
    let d = eui_borrow_definition();
    let button = eui_node(d, "borrow");
    let status = eui_node(d, "status");
    let offer_available = available == "available" && book != "";
    {
        book: if button.argument == "book.id" { book } else { "" },
        available: available,
        message: if status.text == "offer.publicMessage" { message } else { "" },
        revision: revision,
        label: if button.label == "messages.borrow" { "Borrow" } else { "" },
        action: button.action,
        enabled: if button.enabled == "offer.available" { offer_available } else { false },
    }
}
