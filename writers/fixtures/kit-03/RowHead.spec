spec 0.3

package ui::kit;

use ui;

// The head of an OpenRow, a title, then a line about it, then badges, on one line; pressing it opens the row. It holds texts and pictures, no link and no control.
Component kitRowHead {
    symbol: "RowHead";
    parameters: [kitRowHead_p_id];
    slots: [kitRowHead_s_children];
    body: kitRowHead_n0;
}

Parameter kitRowHead_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitRowHead_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitRowHead_n0 {
    form: ui::BodyForm.Element;
    element: kitRowHead_n0_el;
}

Element kitRowHead_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitRowHead_n0_id;
    appearance: kitRowHead_n0_app;
    semantics: kitRowHead_n0_sem;
    children: [kitRowHead_n1];
}

Binding kitRowHead_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitRowHead_n0_app {
    variant: kitRowHead_n0_variant;
}

TextRuns kitRowHead_n0_variant {
    runs: [kitRowHead_n0_variant_r0];
}

Run kitRowHead_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-row-head";
}

Semantics kitRowHead_n0_sem {
    role: ui::Role.Group;
    control: ui::Control.Summary;
}

Body kitRowHead_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitRowHead_n1_slot;
}

SlotRef kitRowHead_n1_slot {
    name: "children";
}
