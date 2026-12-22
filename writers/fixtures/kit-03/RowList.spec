spec 0.3

package ui::kit;

use ui;

// A labelled collection of rows ruled apart from one another, such as OpenRow components.
Component kitRowList {
    symbol: "RowList";
    parameters: [kitRowList_p_id, kitRowList_p_label];
    slots: [kitRowList_s_children];
    body: kitRowList_n0;
}

Parameter kitRowList_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitRowList_p_label {
    name: "label";
    valueType: "Text";
}

SlotDecl kitRowList_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitRowList_n0 {
    form: ui::BodyForm.Element;
    element: kitRowList_n0_el;
}

Element kitRowList_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitRowList_n0_id;
    appearance: kitRowList_n0_app;
    semantics: kitRowList_n0_sem;
    children: [kitRowList_n1];
}

Binding kitRowList_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitRowList_n0_app {
    variant: kitRowList_n0_variant;
}

TextRuns kitRowList_n0_variant {
    runs: [kitRowList_n0_variant_r0];
}

Run kitRowList_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-row-list";
}

Semantics kitRowList_n0_sem {
    role: ui::Role.Collection;
    control: ui::Control.Collection;
    label: kitRowList_n0_label;
}

TextRuns kitRowList_n0_label {
    runs: [kitRowList_n0_label_r0];
}

Run kitRowList_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitRowList_n0_label_r0_v;
}

Binding kitRowList_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitRowList_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitRowList_n1_slot;
}

SlotRef kitRowList_n1_slot {
    name: "children";
}
