spec 0.3

package ui::kit;

use ui;

// Several views of which one shows; the View a link of the page names by its anchor, itself or something in it, and the first while no link has named one. It needs no script. Its children are View components.
Component kitViews {
    symbol: "Views";
    parameters: [kitViews_p_id];
    slots: [kitViews_s_children];
    body: kitViews_n0;
}

Parameter kitViews_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitViews_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitViews_n0 {
    form: ui::BodyForm.Element;
    element: kitViews_n0_el;
}

Element kitViews_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitViews_n0_id;
    appearance: kitViews_n0_app;
    semantics: kitViews_n0_sem;
    children: [kitViews_n1];
}

Binding kitViews_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitViews_n0_app {
    variant: kitViews_n0_variant;
}

TextRuns kitViews_n0_variant {
    runs: [kitViews_n0_variant_r0];
}

Run kitViews_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-views";
}

Semantics kitViews_n0_sem {
    role: ui::Role.Group;
}

Body kitViews_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitViews_n1_slot;
}

SlotRef kitViews_n1_slot {
    name: "children";
}
