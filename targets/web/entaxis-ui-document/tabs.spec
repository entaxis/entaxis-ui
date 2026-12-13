part entaxis-ui-document;

/// Every panel belongs to exactly one set. Radio names and IDs come from checked page IDs.
fn valid_tabs(nodes: List<entaxis-ui::PageNode>) -> Bool {
    let groups = filter(
        nodes,
        |n| default(n.style, "") == "kit-tabs" && default(n.role, "") != "code",
    );
    let tabs = filter(
        nodes,
        |n| default(n.style, "") == "kit-tab" && default(n.role, "") != "code",
    );
    let panels = flatten(map(groups, |n| default(n.children, [])));
    len(panels) == len(tabs) && all(
        groups + tabs,
        |n| n.kind == "Column" && default(n.role, "") == "group"
            && trim(default(n.label, "")) != ""
            && len(default(n.children, [])) > 0
            && matches_regex(n.id, "^[a-zA-Z0-9_-]+$"),
    )
        && all(panels, |n| default(n.style, "") == "kit-tab" && default(n.role, "") == "group")
        && all(
            groups,
            |n| {
                let names = map(n.children, |tab| trim(tab.label));
                len(set(names)) == len(names)
            },
        )
}

/// Keep all labels above the selected panel, even when the row wraps.
fn tab_styles() -> String {
    "\n.kit-tabs { display:flex; flex-wrap:wrap; width:100%; min-width:0; border:0; margin:0; \
        padding:0; box-sizing:border-box; align-items:stretch; overflow-wrap:anywhere \
        }\n.kit-tabs>legend,.kit-tabs>input { position:absolute; width:1px; height:1px; \
        margin:0; padding:0; overflow:hidden; clip-path:inset(50%); white-space:nowrap \
        }\n.kit-tabs>label { order:1; display:grid; place-items:center; box-sizing:border-box; \
        max-width:100%; min-height:44px; min-width:44px; padding:.5rem .75rem; cursor:pointer; \
        font-weight:600; border-block:3px solid transparent }\n.kit-tabs>input:checked+label { \
        border-bottom-color:currentColor; color:var(--kit-accent) }\n.kit-tabs>label:hover { \
        color:var(--kit-accent) }\n.kit-tabs>input:focus-visible+label { outline:2px solid \
        currentColor; outline-offset:-4px }\n.kit-tabs>.kit-panel { display:none; order:2; \
        flex:1 0 100%; min-width:0; padding-top:var(--kit-space); border-top:1px solid \
        var(--kit-accent) }\n.kit-tabs>input:checked+label+.kit-panel { display:flex; \
        flex-direction:column; gap:var(--kit-space); align-items:flex-start }\n"
}

/// Exercise a pair and its refusal cases through the document target.
fn tab_shapes() -> Bool {
    let text = {kind: "Text", id: "copy", text: "Hello"};
    let panel = {
        kind: "Column",
        role: "group",
        id: "first",
        style: "kit-tab",
        label: "One",
        children: [text],
    };
    let other = merge(panel, {id: "second", label: "Two", children: [put(text, "id", "other")]});
    let pair = {
        kind: "Column",
        role: "group",
        id: "pair",
        style: "kit-tabs",
        label: "Example",
        children: [panel, other],
    };
    document_supported(pair) && count(split(DocumentNode(pair), " checked"), |s| s != "") == 2
        && !document_supported(panel)
        && !document_supported(put(pair, "children", [text]))
        && !document_supported(put(pair, "children", []))
        && !document_supported(put(pair, "label", " "))
        && !document_supported(put(pair, "children", [panel, put(other, "label", " One ")]))
}

examples tab_shapes {
    case() => true;
}

/// Native radio groups support arrow keys without scripts. An editor may share one native text area
/// across files and handle the selected ID itself.
component TabStrip(n: entaxis-ui::PageNode, panels: Bool) {
    <fieldset id={n.id} class="kit-tabs">
      <legend>{n.label}</legend>
      <Each of={range(len(n.children))} as="i">
        <input type="radio" name={n.id} id={n.children[i].id} checked={i == 0} />
        <label for={n.children[i].id}>{n.children[i].label}</label>
        <If test={panels}>
          <div class="kit-panel">
            <Each of={n.children[i].children} as="child">
              <DocumentNode n={child} />
            </Each>
          </div>
        </If>
      </Each>
    </fieldset>
}

/// Native HTML elements group mutually exclusive choices.
element fieldset {
    extends: "global";
}

/// A fieldset's accessible name.
element legend {
    extends: "global";
}
