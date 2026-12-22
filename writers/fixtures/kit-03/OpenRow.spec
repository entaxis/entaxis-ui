spec 0.3

package ui::kit;

use ui;

// A row a person opens; its first part is the RowHead, which always shows, and the rest shows while the row is open.
Component kitOpenRow {
    symbol: "OpenRow";
    parameters: [kitOpenRow_p_id];
    slots: [kitOpenRow_s_children];
    body: kitOpenRow_n0;
}

Parameter kitOpenRow_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitOpenRow_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitOpenRow_n0 {
    form: ui::BodyForm.Element;
    element: kitOpenRow_n0_el;
}

Element kitOpenRow_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitOpenRow_n0_id;
    appearance: kitOpenRow_n0_app;
    semantics: kitOpenRow_n0_sem;
    children: [kitOpenRow_n1];
}

Binding kitOpenRow_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitOpenRow_n0_app {
    variant: kitOpenRow_n0_variant;
}

TextRuns kitOpenRow_n0_variant {
    runs: [kitOpenRow_n0_variant_r0];
}

Run kitOpenRow_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-open-row";
}

Semantics kitOpenRow_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Disclosure;
}

Body kitOpenRow_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitOpenRow_n1_slot;
}

SlotRef kitOpenRow_n1_slot {
    name: "children";
}
