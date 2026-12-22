spec 0.3

package ui::kit;

use ui;

// One view of a Views; a link to its anchor shows it in place of the others.
Component kitView {
    symbol: "View";
    parameters: [kitView_p_id];
    slots: [kitView_s_children];
    body: kitView_n0;
}

Parameter kitView_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitView_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitView_n0 {
    form: ui::BodyForm.Element;
    element: kitView_n0_el;
}

Element kitView_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitView_n0_id;
    appearance: kitView_n0_app;
    semantics: kitView_n0_sem;
    children: [kitView_n1];
}

Binding kitView_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitView_n0_app {
    variant: kitView_n0_variant;
}

TextRuns kitView_n0_variant {
    runs: [kitView_n0_variant_r0];
}

Run kitView_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-view";
}

Semantics kitView_n0_sem {
    role: ui::Role.Group;
}

Body kitView_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitView_n1_slot;
}

SlotRef kitView_n1_slot {
    name: "children";
}
