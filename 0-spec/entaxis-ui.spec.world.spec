// entaxis-ui.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui;

/// Project the checked chapter definition with its typed input. The site validates the supplied
/// href against its page table before accepting a build.
fn eui_chapter(id: String, number: String, title: String, lead: String, minutes: String,
    href: String) -> ChapterView {
    let d = eui_chapter_definition();
    let link = eui_node(d, d.root);
    let col = eui_node(d, link.children[0]);
    let scope = {c: {id: id, number: number, title: title, lead: lead, minutes: minutes}};
    let key = eval_expr(link.argument, scope);
    let name = eval_expr(link.label, scope);
    let valid = trim(name) != "" && key != "" && matches_regex(href, "^[a-zA-Z0-9_-]+[.]html$");
    {
        instance: ["chapters", key, link.id],
        role: lower(link.kind),
        name: name,
        content: map(col.children, |ref| eui_chapter_run(eui_node(d, ref), scope.c)),
        destination: {route: link.route, id: key},
        href: if valid { href } else { "" },
        available: valid,
    }
}

/// Resolve one text field from the chapter snapshot.
fn eui_chapter_run(node: UiNode, c: Map<String, String>) -> UiRun {
    {id: node.id, role: node.role, text: eval_expr(node.text, {c: c})}
}

/// A host-supplied public offer. The action is still subject to the host's decision.
fn eui_borrow(book: String, available: String, message: String, revision: Int) -> BorrowView {
    let d = eui_borrow_definition();
    let button = eui_node(d, "borrow");
    let status = eui_node(d, "status");
    let scope = {
        book: {id: book},
        offer: {available: available == "available" && book != "", publicMessage: message},
        messages: {borrow: "Borrow"},
    };
    {
        book: eval_expr(button.argument, scope),
        available: available,
        message: eval_expr(status.text, scope),
        revision: revision,
        label: eval_expr(button.label, scope),
        action: button.action,
        enabled: eval_expr(button.enabled, scope),
    }
}
