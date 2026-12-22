spec 0.3

package ui::kit;

use ui;

// A framed bar of the facts and controls of a page or a section, which wraps on a narrow screen.
Component kitToolbar {
    symbol: "Toolbar";
    parameters: [kitToolbar_p_id];
    slots: [kitToolbar_s_children];
    body: kitToolbar_n0;
}

Parameter kitToolbar_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitToolbar_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitToolbar_n0 {
    form: ui::BodyForm.Element;
    element: kitToolbar_n0_el;
}

Element kitToolbar_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitToolbar_n0_id;
    appearance: kitToolbar_n0_app;
    semantics: kitToolbar_n0_sem;
    children: [kitToolbar_n1];
}

Binding kitToolbar_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitToolbar_n0_app {
    variant: kitToolbar_n0_variant;
}

TextRuns kitToolbar_n0_variant {
    runs: [kitToolbar_n0_variant_r0];
}

Run kitToolbar_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-toolbar";
}

Semantics kitToolbar_n0_sem {
    role: ui::Role.Group;
}

Body kitToolbar_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitToolbar_n1_slot;
}

SlotRef kitToolbar_n1_slot {
    name: "children";
}
