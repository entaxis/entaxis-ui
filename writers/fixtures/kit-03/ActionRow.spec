spec 0.3

package ui::kit;

use ui;

// A row of actions, such as buttons or disclosures, that wraps on a narrow screen; an opened disclosure takes the whole width of the row.
Component kitActionRow {
    symbol: "ActionRow";
    parameters: [kitActionRow_p_id];
    slots: [kitActionRow_s_children];
    body: kitActionRow_n0;
}

Parameter kitActionRow_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitActionRow_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitActionRow_n0 {
    form: ui::BodyForm.Element;
    element: kitActionRow_n0_el;
}

Element kitActionRow_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitActionRow_n0_id;
    appearance: kitActionRow_n0_app;
    semantics: kitActionRow_n0_sem;
    children: [kitActionRow_n1];
}

Binding kitActionRow_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitActionRow_n0_app {
    variant: kitActionRow_n0_variant;
}

TextRuns kitActionRow_n0_variant {
    runs: [kitActionRow_n0_variant_r0];
}

Run kitActionRow_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-actions";
}

Semantics kitActionRow_n0_sem {
    role: ui::Role.Group;
}

Body kitActionRow_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitActionRow_n1_slot;
}

SlotRef kitActionRow_n1_slot {
    name: "children";
}
