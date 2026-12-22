spec 0.3

package ui::kit;

use ui;

// A button that opens a list of links over what stands below it; its children are TextLink components, and a link chosen closes it.
Component kitMenu {
    symbol: "Menu";
    parameters: [kitMenu_p_id, kitMenu_p_label];
    slots: [kitMenu_s_children];
    body: kitMenu_n0;
}

Parameter kitMenu_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitMenu_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitMenu_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitMenu_n0 {
    form: ui::BodyForm.Element;
    element: kitMenu_n0_el;
}

Element kitMenu_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitMenu_n0_id;
    appearance: kitMenu_n0_app;
    semantics: kitMenu_n0_sem;
    children: [kitMenu_n1];
}

Binding kitMenu_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitMenu_n0_app {
    variant: kitMenu_n0_variant;
}

TextRuns kitMenu_n0_variant {
    runs: [kitMenu_n0_variant_r0];
}

Run kitMenu_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-menu";
}

Semantics kitMenu_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Menu;
    label: kitMenu_n0_label;
}

TextRuns kitMenu_n0_label {
    runs: [kitMenu_n0_label_r0];
}

Run kitMenu_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitMenu_n0_label_r0_v;
}

Binding kitMenu_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitMenu_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitMenu_n1_slot;
}

SlotRef kitMenu_n1_slot {
    name: "children";
}
