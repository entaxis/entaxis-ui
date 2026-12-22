spec 0.3

package ui::kit;

use ui;

// One thing in the middle and what stands before and after it, joined to it by lines. Its children are a HubBefore, the HubCenter and a HubAfter; on a narrow page the center stands above the two sides and the lines are gone.
Component kitHub {
    symbol: "Hub";
    parameters: [kitHub_p_id];
    slots: [kitHub_s_children];
    body: kitHub_n0;
}

Parameter kitHub_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitHub_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitHub_n0 {
    form: ui::BodyForm.Element;
    element: kitHub_n0_el;
}

Element kitHub_n0_el {
    id: "n0";
    kind: ui::ElementKind.Row;
    anchor: kitHub_n0_id;
    appearance: kitHub_n0_app;
    semantics: kitHub_n0_sem;
    children: [kitHub_n1];
}

Binding kitHub_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitHub_n0_app {
    variant: kitHub_n0_variant;
}

TextRuns kitHub_n0_variant {
    runs: [kitHub_n0_variant_r0];
}

Run kitHub_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-hub";
}

Semantics kitHub_n0_sem {
    role: ui::Role.Group;
}

Body kitHub_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitHub_n1_slot;
}

SlotRef kitHub_n1_slot {
    name: "children";
}
