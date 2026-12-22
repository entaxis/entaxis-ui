spec 0.3

package ui::kit;

use ui;

// What stands before the center of a Hub, a Label above its HubNodes; a side whose HubNodes has no item shows nothing.
Component kitHubBefore {
    symbol: "HubBefore";
    parameters: [kitHubBefore_p_id];
    slots: [kitHubBefore_s_children];
    body: kitHubBefore_n0;
}

Parameter kitHubBefore_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitHubBefore_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitHubBefore_n0 {
    form: ui::BodyForm.Element;
    element: kitHubBefore_n0_el;
}

Element kitHubBefore_n0_el {
    id: "n0";
    kind: ui::ElementKind.Column;
    anchor: kitHubBefore_n0_id;
    appearance: kitHubBefore_n0_app;
    semantics: kitHubBefore_n0_sem;
    children: [kitHubBefore_n1];
}

Binding kitHubBefore_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Appearance kitHubBefore_n0_app {
    variant: kitHubBefore_n0_variant;
}

TextRuns kitHubBefore_n0_variant {
    runs: [kitHubBefore_n0_variant_r0];
}

Run kitHubBefore_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-hub-before";
}

Semantics kitHubBefore_n0_sem {
    role: ui::Role.Group;
}

Body kitHubBefore_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitHubBefore_n1_slot;
}

SlotRef kitHubBefore_n1_slot {
    name: "children";
}
